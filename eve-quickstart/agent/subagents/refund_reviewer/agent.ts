import { defineAgent } from "eve";
import { anthropic } from "eve/models/anthropic";

export default defineAgent({
  description:
    "Decide whether an order qualifies for a refund. Send the order details (item, price, status, delivery date, opened or not), today's date, and the customer's reason.",
  model: anthropic(),
});
