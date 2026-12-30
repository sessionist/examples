# Sessionist + Vercel AI SDK quickstart

A small [AI SDK](https://ai-sdk.dev) agent that records every run to [Sessionist](https://www.sessionist.ai) on your machine. One file does it: [`sessionist.ts`](sessionist.ts).

The agent is a support desk for a kitchen shop. It has one tool, `lookup_order`, and one subagent, `refund_reviewer`, so a single question produces model calls, a tool call and a hand-off.

## Run it

Node 24 or newer.

```bash
npx sessionist                  # in another terminal: starts the recorder on localhost:4318
cp .env.example .env.local      # then set ANTHROPIC_API_KEY
npm install
npm start
```

`npm start` asks the agent:

> Order A-1002 arrived but I never opened the box. Can I get a refund?

Pass your own question after `--`, for example `npm start -- "Where is order A-1003?"`.

## What gets recorded

Verified 2026-12-07 with ai 7.1.1, @ai-sdk/otel 1.0.191 and Sessionist 0.2.1. That one question is stored as one run:

- the `support_desk` turn, and the `refund_reviewer` turn nested inside the tool call that started it
- four model calls, three by the desk agent and one by the reviewer, each with the exact input the model received: messages, system instructions and tool definitions
- the `lookup_order` call with its arguments and the order it returned
- the hand-off to `refund_reviewer`, with the message it was sent and the decision it gave
- the AI SDK's own `step` spans, kept as plain steps

With Sessionist attached to your coding agent, ask it about the run:

> Why was the refund for A-1002 denied in the last run?

## Add it to your own AI SDK program

```bash
npm install @ai-sdk/otel @opentelemetry/sdk-trace-node @opentelemetry/exporter-trace-otlp-proto @opentelemetry/resources
```

Then copy `sessionist.ts` into your project and load it before your program:

```bash
node --import ./sessionist.ts main.ts
```

Importing it on the first line of your entry file works too. If your app already registers an OpenTelemetry tracer provider, add the exporter to it as one more span processor and keep the `registerTelemetry` line.

The AI SDK records prompts and responses by default once an integration is registered; `recordInputs` and `recordOutputs` in a call's `telemetry` setting turn that off. See the [AI SDK's telemetry docs](https://ai-sdk.dev/docs/ai-sdk-core/telemetry).

The AI SDK sends no conversation id, so Sessionist groups runs by service name and time. `sessionist.ts` names the service `ai-sdk-quickstart`; set `OTEL_SERVICE_NAME` to change it, and `SESSIONIST_OTLP_URL` if the recorder listens somewhere other than `http://127.0.0.1:4318/v1/traces`.
