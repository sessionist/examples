# Sessionist + Google ADK quickstart

A small [Agent Development Kit](https://adk.dev) agent that records every run to [Sessionist](https://www.sessionist.ai) on your machine. Three settings do it, in [`.env.example`](.env.example); the agent's code has nothing about telemetry in it.

The agent is a support desk for a kitchen shop. It has one tool, `lookup_order`, and one subagent, `refund_reviewer`, so a single question produces model calls, a tool call and a hand-off. It calls Gemini.

## Run it

Python 3.10 or newer.

```bash
npx sessionist                  # in another terminal: starts the recorder on localhost:4318
cp .env.example .env            # then set GOOGLE_API_KEY (a Gemini API key from Google AI Studio)
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

`python main.py` asks the agent:

> Order A-1002 arrived but I never opened the box. Can I get a refund?

Pass your own question as an argument, for example `python main.py "Where is order A-1003?"`.

## What gets recorded

Verified 2026-12-29 with google-adk 2.17.1, google-genai 3.12.0 and Sessionist 0.2.2. That one question is stored as one run, grouped by ADK's session id, with:

- ADK's `invoke_workflow` span around the run, the `support_desk` turn inside it, and the `refund_reviewer` turn beside the tool call that started it
- four model calls, three by the desk agent and one by the reviewer, each with the exact input the model received: messages, system instructions and tool definitions
- the `lookup_order` call with its arguments and the order it returned
- the hand-off to `refund_reviewer`, with the request it was sent and the decision it gave
- for each model call, the model asked for, the model that answered, and its token counts

With Sessionist attached to your coding agent, ask it about the run:

> Why was the refund for A-1002 denied in the last run?

## Add it to your own ADK agent

```bash
pip install "google-adk[otel]"
```

Then set three variables in the environment ADK starts in:

```bash
export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://127.0.0.1:4318/v1/traces
export OTEL_SERVICE_NAME=my-agent
export OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT=SPAN_ONLY
```

`adk web` and `adk api_server` read them when they start, so they must be set before the command runs: ADK loads an agent's `.env` later, when the agent is first used. To keep them in `.env`, start ADK with `dotenv run -- adk web`. A server started this way also records one span per HTTP request, kept as plain steps.

In a script of your own, call `maybe_set_otel_providers()` from `google.adk.telemetry.setup` once before the first run, as [`main.py`](main.py) does. `adk run` does not set up an exporter. If your program already sets a tracer provider, ADK leaves it as it is; add an exporter for this address to yours as one more span processor.

ADK leaves prompts and responses out of its telemetry unless `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` says otherwise; `SPAN_ONLY` puts them on the spans, `EVENT_ONLY` sends them as log records instead, and `SPAN_AND_EVENT` does both. A `RunConfig`'s `telemetry` setting changes it for one run. See [ADK's tracing docs](https://adk.dev/observability/traces/) and [logging docs](https://adk.dev/observability/logging/).
