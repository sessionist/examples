# Sessionist + Mastra quickstart

A small [Mastra](https://mastra.ai) agent that records every run to [Sessionist](https://www.sessionist.ai) on your machine. One block does it: the `observability` setting in [`mastra.ts`](mastra.ts).

The agent is a support desk for a kitchen shop. It has one tool, `lookup_order`, and one subagent, `refund_reviewer`, so a single question produces model calls, a tool call and a hand-off.

## Run it

Node 24 or newer.

```bash
npx sessionist                  # in another terminal: starts the recorder on localhost:4318
cp .env.example .env.local      # then set OPENAI_API_KEY
npm install
npm start
```

`npm start` asks the agent:

> Order A-1002 arrived but I never opened the box. Can I get a refund?

Pass your own question after `--`, for example `npm start -- "Where is order A-1003?"`.

## What gets recorded

Verified 2026-12-29 with @mastra/core 1.91.0, @mastra/observability 1.25.3, @mastra/otel-exporter 1.7.1 and Sessionist 0.2.2. That one question is stored as one run:

- the `support_desk` turn, and the `refund_reviewer` turn nested inside the tool call that started it, each with its system instructions
- four model calls, three by the desk agent and one by the reviewer, each with the messages Mastra recorded for it and the model's reply. The reviewer's call holds its own instructions, the desk agent's instructions, the customer's question and the message it was sent
- the `lookup_order` call with its arguments and the order it returned. In the desk agent's later model calls it appears in the messages as the markers `[tool: lookup_order]` and `[tool-result: lookup_order]`
- the hand-off to `refund_reviewer`, recorded as the tool call `agent-refund_reviewer`, with the message it was sent and the decision it gave
- Mastra's own `model_generation`, `agent_step`, `processor_run`, `model_chunk`, `mapping` and `generic` spans, kept as plain steps. Each `agent_step` carries the response headers the model provider returned

With Sessionist attached to your coding agent, ask it about the run:

> Why was the refund for A-1002 denied in the last run?

## Add it to your own Mastra project

```bash
npm install @mastra/observability @mastra/otel-exporter
```

Then add the `observability` block to your `Mastra` instance, as [`mastra.ts`](mastra.ts) does:

```ts
import { Mastra } from "@mastra/core";
import { Observability } from "@mastra/observability";
import { OtelExporter } from "@mastra/otel-exporter";

export const mastra = new Mastra({
  // ...your agents and everything else you already pass
  observability: new Observability({
    configs: {
      otel: {
        serviceName: process.env.OTEL_SERVICE_NAME ?? "my-agent",
        exporters: [
          new OtelExporter({
            provider: {
              custom: { endpoint: process.env.SESSIONIST_OTLP_URL ?? "http://127.0.0.1:4318/v1/traces" },
            },
          }),
        ],
      },
    },
  }),
});
```

That is the whole change. npm installs the OTLP packages the exporter loads along with `@mastra/otel-exporter`, and the `custom` provider's default protocol, `http/json`, is one Sessionist reads, so there is no `protocol` to set and no other package to add. If your instance already has an `observability` config, add the `OtelExporter` to that config's `exporters` list; the exporters already there keep working.

Runs are recorded for agents registered on the instance and fetched from it, as `main.ts` does with `mastra.getAgent("support_desk")`. The exporter sends in batches, so a script that exits as soon as its work is done calls `await mastra.observability.flush()` first; without it the run is not sent.

Mastra records prompts, replies, tool arguments and tool results by default. `hideInput` and `hideOutput` in a call's `tracingOptions` take them out of the model and tool steps. With the versions above, the agents' system instructions are still recorded, and a subagent's reply stays in the metadata of one `model_chunk` span. See [Mastra's OpenTelemetry exporter page](https://mastra.ai/integrations/observability/opentelemetry) and its [tracing docs](https://mastra.ai/docs/observability/tracing/overview).

Without a memory thread Mastra sends no conversation id, so Sessionist groups runs by service name and time. `mastra.ts` names the service `mastra-quickstart`; set `OTEL_SERVICE_NAME` to change it, and `SESSIONIST_OTLP_URL` if the recorder listens somewhere other than `http://127.0.0.1:4318/v1/traces`.
