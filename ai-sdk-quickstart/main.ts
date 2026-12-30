import { supportDesk } from "./agent.ts";

// Ask one question from the command line, or the default one.
const question =
  process.argv.slice(2).join(" ") || "Order A-1002 arrived but I never opened the box. Can I get a refund?";

const result = await supportDesk.generate({ prompt: question });
console.log(result.text);
