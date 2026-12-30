import json
from datetime import date

from agent_framework import Agent
from agent_framework.openai import OpenAIChatClient

MODEL = "gpt-5.4-mini"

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


def lookup_order(order_id: str) -> str:
    """Look up one order by its id. Returns the item, price, status, delivery date, and whether the box was opened.

    Args:
        order_id: The order id, for example A-1002.
    """
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return json.dumps({"found": False, "order_id": order_id})
    return json.dumps({"found": True, "order_id": order_id, **order})


# One client for both agents. It reads OPENAI_API_KEY from the environment.
client = OpenAIChatClient(model=MODEL)

# The subagent: its own instructions and its own context.
refund_reviewer = Agent(
    client=client,
    name="refund_reviewer",
    description="Decide whether an order qualifies for a refund.",
    instructions=REVIEWER_INSTRUCTIONS,
)

# The desk agent. The framework drives the loop: model call, tools, model call.
support_desk = Agent(
    client=client,
    name="support_desk",
    instructions=DESK_INSTRUCTIONS,
    tools=[
        lookup_order,
        # as_tool() makes the reviewer a tool the desk agent calls with one message.
        refund_reviewer.as_tool(
            arg_name="message",
            arg_description="The order details (item, price, status, delivery date, opened or not), today's date, and the customer's reason.",
        ),
    ],
)
