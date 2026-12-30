import { anthropic } from "@ai-sdk/anthropic";
import { ToolLoopAgent, tool } from "ai";
import { z } from "zod";

// Calls Anthropic directly; reads ANTHROPIC_API_KEY from the environment or .env.local.
const model = anthropic("claude-sonnet-5-5");

// Canned orders, so the example runs with no database and no network.
const ORDERS: Record<
  string,
  { item: string; priceUsd: number; status: string; deliveredOn: string | null; opened: boolean }
> = {
  "A-1001": { item: "Cast iron skillet, 12 inch", priceUsd: 64, status: "delivered", deliveredOn: "2026-11-28", opened: true },
  "A-1002": { item: "Stand mixer, 5 quart", priceUsd: 329, status: "delivered", deliveredOn: "2026-10-02", opened: false },
  "A-1003": { item: "Chef's knife, 8 inch", priceUsd: 118, status: "in transit", deliveredOn: null, opened: false },
};

const lookupOrder = tool({
  description: "Look up one order by its id. Returns the item, price, status, delivery date, and whether the box was opened.",
  inputSchema: z.object({ orderId: z.string().min(1) }),
  execute: async ({ orderId }) => {
    const order = ORDERS[orderId.trim().toUpperCase()];
    if (order === undefined) return { found: false, orderId };
    return { found: true, orderId, ...order };
  },
});

// The subagent: its own instructions and its own context, called by the desk agent through a tool.
const refundReviewer = new ToolLoopAgent({
  model,
  telemetry: { functionId: "refund_reviewer" },
  instructions: `# Identity

You review refund requests for a small online shop that sells kitchen equipment. You receive one order and the customer's reason, and you return a decision.

# Policy

- An order that has not been delivered can be cancelled for a full refund.
- A delivered order can be refunded in full within 30 days of delivery if the box is unopened.
- A delivered, opened order can be refunded within 30 days only if the customer reports a defect; otherwise offer store credit.
- After 30 days from delivery there is no refund.

# Reply

Reply with one line starting \`APPROVE\`, \`STORE CREDIT\` or \`DENY\`, then one sentence giving the rule that applied. If the message is missing the delivery date or today's date, say which is missing and decide nothing.`,
});

const askRefundReviewer = tool({
  description:
    "Decide whether an order qualifies for a refund. Send the order details (item, price, status, delivery date, opened or not), today's date, and the customer's reason.",
  inputSchema: z.object({ message: z.string().min(1) }),
  execute: async ({ message }, { abortSignal }) => {
    const result = await refundReviewer.generate({ prompt: message, abortSignal });
    return result.text;
  },
});

export const supportDesk = new ToolLoopAgent({
  model,
  telemetry: { functionId: "support_desk" },
  tools: { lookup_order: lookupOrder, refund_reviewer: askRefundReviewer },
  instructions: `# Identity

You are the support desk agent for a small online shop that sells kitchen equipment. Today's date is ${new Date().toISOString().slice(0, 10)}.

# How you work

- When a customer mentions an order, call \`lookup_order\` with the order id before saying anything about it. Never guess an order's contents, status, or dates.
- When a customer asks for a refund or a return, look the order up first, then send the order details, today's date and the customer's reason to \`refund_reviewer\` and wait for its decision. You do not decide refunds yourself.
- Tell the customer the decision in two or three plain sentences, including the reason the reviewer gave.
- If an order id is not found, say so and ask the customer to check it.`,
});
