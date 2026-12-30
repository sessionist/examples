import { defineTool } from "eve/tools";
import { z } from "zod";

// Canned orders, so the example runs with no database and no network.
const ORDERS: Record<
  string,
  { item: string; priceUsd: number; status: string; deliveredOn: string | null; opened: boolean }
> = {
  "A-1001": { item: "Cast iron skillet, 12 inch", priceUsd: 64, status: "delivered", deliveredOn: "2026-11-28", opened: true },
  "A-1002": { item: "Stand mixer, 5 quart", priceUsd: 329, status: "delivered", deliveredOn: "2026-10-02", opened: false },
  "A-1003": { item: "Chef's knife, 8 inch", priceUsd: 118, status: "in transit", deliveredOn: null, opened: false },
};

export default defineTool({
  description: "Look up one order by its id. Returns the item, price, status, delivery date, and whether the box was opened.",
  inputSchema: z.object({ orderId: z.string().min(1) }),
  async execute({ orderId }) {
    const order = ORDERS[orderId.trim().toUpperCase()];
    if (order === undefined) return { found: false, orderId };
    return { found: true, orderId, ...order };
  },
});
