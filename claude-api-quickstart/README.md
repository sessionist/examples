# Sessionist + Claude API SDK quickstart

A small agent built on the [Anthropic Python SDK](https://platform.claude.com/docs/en/api/client-sdks) that records every run to [Sessionist](https://www.sessionist.ai) on your machine. One file does it: [`sessionist_otel.py`](sessionist_otel.py).

The agent is a support desk for a kitchen shop, run by the SDK's tool runner. It has one tool, `lookup_order`, and one subagent, `refund_reviewer`, so a single question produces model calls, a tool call and a hand-off.

## Run it

Python 3.10 or newer.

```bash
npx sessionist                  # in another terminal: starts the recorder on localhost:4318
cp .env.example .env            # then set ANTHROPIC_API_KEY
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

`python main.py` asks the agent:

> Order A-1002 arrived but I never opened the box. Can I get a refund?

Pass your own question as an argument, for example `python main.py "Where is order A-1003?"`.

## What gets recorded

Verified 2026-12-11 with anthropic 2.20.0 and Sessionist 0.2.1. That one question is stored as one run:

- the desk agent's tool-runner loop, and the `refund_reviewer` loop nested inside the tool call that started it
- four model calls, three by the desk agent and one by the reviewer, each with the messages that request sent and the reply it got
- the `lookup_order` call with its arguments; what it returned is on the model call that follows
- the hand-off to `refund_reviewer`, with the message it was sent and the decision it gave

With Sessionist attached to your coding agent, ask it about the run:

> Why was the refund for A-1002 denied in the last run?

## Add it to your own program

```bash
pip install anthropic opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
```

Then copy `sessionist_otel.py` into your project and import it before your first Claude call. If your app already registers an OpenTelemetry tracer provider, add the exporter to it as one more span processor instead: the SDK uses whichever provider is registered.

The SDK's tracing is in beta. It leaves prompts and responses out of its spans unless content mode is on. Set `ANTHROPIC_OPEN_TELEMETRY_TRACES_CONTENT_MODE=content` in the environment, or pass the option to the client as [`main.py`](main.py) does:

```python
client = Anthropic(open_telemetry={"traces": {"content_mode": "content"}})
```

A client given the option in code reads none of the `ANTHROPIC_OPEN_TELEMETRY*` variables. `main.py` also sets `conversation_id`, which the SDK writes on every span, so each run is stored as its own session.

The tool runner keeps the conversation in a server-held thread by default, so a later model call records only the messages added since the one before. Created with `thread=False`, the runner sends, and records, the whole conversation on every call.

Set `OTEL_SERVICE_NAME` to rename the service, and `SESSIONIST_OTLP_URL` if the recorder listens somewhere other than `http://127.0.0.1:4318/v1/traces`.
