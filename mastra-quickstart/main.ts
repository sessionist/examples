import { mastra } from "./mastra.ts";

// Ask one question from the command line, or the default one.
const question =
  process.argv.slice(2).join(" ") || "Order A-1002 arrived but I never opened the box. Can I get a refund?";

const result = await mastra.getAgent("support_desk").generate(question);
console.log(result.text);

// A script ends as soon as its work is done, so send what is still buffered before it does.
await mastra.observability.flush();
