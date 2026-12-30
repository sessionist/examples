import json
from datetime import date

from anthropic import Anthropic, beta_tool

MODEL = "claude-sonnet-5-5"

# If the model declines a request, the API re-runs it on a fallback model inside the same call.
REFUSAL_FALLBACK = {"betas": ["server-side-fallback-2026-07-01"], "fallbacks": "default"}

# Canned orders, so the example runs with no database and no network.
ORDERS = {
    "A-1001": {"item": "Cast iron skillet, 12 inch", "price_usd": 64, "status": "delivered", "delivered_on": "2026-11-28", "opened": True},
    "A-1002": {"item": "Stand mixer, 5 quart", "price_usd": 329, "status": "delivered", "delivered_on": "2026-10-02", "opened": False},
    "A-1003": {"item": "Chef's knife, 8 inch", "price_usd": 118, "status": "in transit", "delivered_on": None, "opened": False},
}

REVIEWER_INSTRUCTIONS = """# Identity

You review refund requests for a small online shop that sells kitchen equipment. You receive one order and the customer's reason, and you return a decision.

# Policy

- An order that has not been delivered can be cancelled for a full refund.
- A delivered order can be refunded in full within 30 days of delivery if the box is unopened.
- A delivered, opened order can be refunded within 30 days only if the customer reports a defect; otherwise offer store credit.
- After 30 days from delivery there is no refund.

# Reply

Reply with one line starting `APPROVE`, `STORE CREDIT` or `DENY`, then one sentence giving the rule that applied. If the message is missing the delivery date or today's date, say which is missing and decide nothing."""

DESK_INSTRUCTIONS = f"""# Identity

You are the support desk agent for a small online shop that sells kitchen equipment. Today's date is {date.today().isoformat()}.

# How you work

- When a customer mentions an order, call `lookup_order` with the order id before saying anything about it. Never guess an order's contents, status, or dates.
- When a customer asks for a refund or a return, look the order up first, then send the order details, today's date and the customer's reason to `refund_reviewer` and wait for its decision. You do not decide refunds yourself.
- Tell the customer the decision in two or three plain sentences, including the reason the reviewer gave.
- If an order id is not found, say so and ask the customer to check it."""


def _text(message) -> str:
    return "".join(block.text for block in message.content if block.type == "text")


def support_desk(client: Anthropic, question: str) -> str:
    """Answer one customer question. The tool runner drives the loop: model call, tools, model call."""

    @beta_tool
    def lookup_order(order_id: str) -> str:
        """Look up one order by its id. Returns the item, price, status, delivery date, and whether the box was opened.

        Args:
            order_id: The order id, for example A-1002.
        """
        order = ORDERS.get(order_id.strip().upper())
        if order is None:
            return json.dumps({"found": False, "order_id": order_id})
        return json.dumps({"found": True, "order_id": order_id, **order})

    @beta_tool
    def refund_reviewer(message: str) -> str:
        """Decide whether an order qualifies for a refund.

        Args:
            message: The order details (item, price, status, delivery date, opened or not), today's date, and the customer's reason.
        """
        # The subagent: its own instructions and its own context, run by a second tool runner.
        decision = client.beta.messages.tool_runner(
            model=MODEL,
            max_tokens=16000,
            **REFUSAL_FALLBACK,
            system=REVIEWER_INSTRUCTIONS,
            tools=[],
            messages=[{"role": "user", "content": message}],
        ).until_done()
        return _text(decision)

    answer = client.beta.messages.tool_runner(
        model=MODEL,
        max_tokens=16000,
        **REFUSAL_FALLBACK,
        system=DESK_INSTRUCTIONS,
        tools=[lookup_order, refund_reviewer],
        messages=[{"role": "user", "content": question}],
    ).until_done()
    return _text(answer)
