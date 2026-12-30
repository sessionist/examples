# Sessionist + eve quickstart

A small [eve](https://eve.dev) agent that records every run to [Sessionist](https://www.sessionist.ai) on your machine. One file does it: [`agent/instrumentation/sessionist.ts`](agent/instrumentation/sessionist.ts).

The agent is a support desk for a kitchen shop. It has one tool, `lookup_order`, and one subagent, `refund_reviewer`, so a single question produces model calls, a tool call and a hand-off.

## Run it

Node 24 or newer.

```bash
npx sessionist                  # in another terminal: starts the recorder on localhost:4318
cp .env.example .env.local      # then set ANTHROPIC_API_KEY
npm install
npx eve dev
```

Ask the agent:

> Order A-1002 arrived but I never opened the box. Can I get a refund?

## What gets recorded

Verified 2026-12-06 with eve 1.9.0 and Sessionist 0.2.1. That one question is stored as one session:

- the agent turn, and the `refund_reviewer` turn inside the same session
- five model calls, four by the desk agent and one by the reviewer, each with the exact input the model received: messages, system instructions and tool definitions
- the `lookup_order` call with its arguments and the order it returned
- the hand-off to `refund_reviewer`, with the message it was sent and the decision it gave
- eve's own spans, such as `agent.step`, kept as plain steps

With Sessionist attached to your coding agent, ask it about the run:

> Why was the refund for A-1002 denied in the last run?

## Add it to your own eve agent

```bash
npm install @vercel/otel
```

Then copy `agent/instrumentation/sessionist.ts` into your agent's `agent/instrumentation/` directory. Nothing else changes; your existing destinations keep receiving their traces.

In development, eve records prompts and responses by default. In preview and production, eve includes content only when its trace policy allows it; see [eve's OpenTelemetry docs](https://eve.dev/docs/observability/otel).

Set `SESSIONIST_OTLP_URL` if the recorder listens somewhere other than `http://127.0.0.1:4318/v1/traces`.
