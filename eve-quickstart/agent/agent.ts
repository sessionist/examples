import { defineAgent } from "eve";
import { anthropic } from "eve/models/anthropic";

// Calls Anthropic directly; reads ANTHROPIC_API_KEY from the environment or .env.local.
export default defineAgent({
  model: anthropic(),
});
