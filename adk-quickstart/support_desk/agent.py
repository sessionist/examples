from datetime import date

from google.adk.agents import LlmAgent

# Gemini, through the Gemini API; reads GOOGLE_API_KEY from the environment or .env.
MODEL = "gemini-3.5-flash"

# Canned orders, so the example runs with no database and no network.
ORDERS = {
    "A-1001": {"item": "Cast iron skillet, 12 inch", "price_usd": 64, "status": "delivered", "delivered_on": "2026-11-28", "opened": True},
    "A-1002": {"item": "Stand mixer, 5 quart", "price_usd": 329, "status": "delivered", "delivered_on": "2026-10-02", "opened": False},
    "A-1003": {"item": "Chef's knife, 8 inch", "price_usd": 118, "status": "in transit", "delivered_on": None, "opened": False},
}


def lookup_order(order_id: str) -> dict:
    """Look up one order by its id.

    Args:
        order_id: The order id, for example A-1002.

    Returns:
        The item, price, status, delivery date, and whether the box was opened.
    """
    order = ORDERS.get(order_id.strip().upper())
    if order is None:
        return {"found": False, "order_id": order_id}
    return {"found": True, "order_id": order_id, **order}


# The subagent: its own instructions, called by the desk agent like a tool.
refund_reviewer = LlmAgent(
    name="refund_reviewer",
    model=MODEL,
    mode="single_turn",
    description=(
        "Decides whether an order qualifies for a refund. Send the order details (item, price, status, "
        "delivery date, opened or not), today's date, and the customer's reason."
    ),
    instruction="""# Identity

You review refund requests for a small online shop that sells kitchen equipment. You receive one order and the customer's reason, and you return a decision.

# Policy

- An order that has not been delivered can be cancelled for a full refund.
- A delivered order can be refunded in full within 30 days of delivery if the box is unopened.
- A delivered, opened order can be refunded within 30 days only if the customer reports a defect; otherwise offer store credit.
- After 30 days from delivery there is no refund.

# Reply

Reply with one line starting `APPROVE`, `STORE CREDIT` or `DENY`, then one sentence giving the rule that applied. If the message is missing the delivery date or today's date, say which is missing and decide nothing.""",
)

root_agent = LlmAgent(
    name="support_desk",
    model=MODEL,
    description="The support desk agent for a small online shop that sells kitchen equipment.",
    tools=[lookup_order],
    sub_agents=[refund_reviewer],
    instruction=f"""# Identity

You are the support desk agent for a small online shop that sells kitchen equipment. Today's date is {date.today().isoformat()}.

# How you work

- When a customer mentions an order, call `lookup_order` with the order id before saying anything about it. Never guess an order's contents, status, or dates.
- When a customer asks for a refund or a return, look the order up first, then send the order details, today's date and the customer's reason to `refund_reviewer` and wait for its decision. You do not decide refunds yourself.
- Tell the customer the decision in two or three plain sentences, including the reason the reviewer gave.
- If an order id is not found, say so and ask the customer to check it.""",
)
