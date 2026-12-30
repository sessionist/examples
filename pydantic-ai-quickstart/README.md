# Sessionist + Pydantic AI quickstart

A small [Pydantic AI](https://pydantic.dev/docs/ai/overview/) agent that records every run to [Sessionist](https://www.sessionist.ai) on your machine. One file does it: [`sessionist_otel.py`](sessionist_otel.py).

The agent is a support desk for a kitchen shop. It has one tool, `lookup_order`, and one subagent, `refund_reviewer`, a second agent that a tool on the desk agent runs, so a single question produces model calls, a tool call and a hand-off. It calls Claude.

## Run it

Python 3.11 or newer.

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

Verified 2026-12-29 with pydantic-ai-slim 2.85.0, anthropic 2.25.0, opentelemetry-sdk 1.46.2 and Sessionist 0.2.2. That one question is stored as one run:

- the `support_desk` turn, and the `refund_reviewer` turn nested inside the tool call that started it
- four model calls, three by the desk agent and one by the reviewer, each with the instructions and messages the model was sent, the tools it was offered, and the reply it gave
- the `lookup_order` call with its arguments and the order it returned
- the hand-off to `refund_reviewer`, with the message it was sent and the decision it gave
- for each model call, the model asked for, the model that answered, and its token counts

With Sessionist attached to your coding agent, ask it about the run:

> Why was the refund for A-1002 denied in the last run?

## Add it to your own Pydantic AI agent

```bash
pip install opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
```

Then copy `sessionist_otel.py` into your project and import it first, before the modules that create your agents. It calls `Agent.instrument_all()`, which turns on Pydantic AI's instrumentation for every agent in the program. Pydantic AI writes its spans to whichever OpenTelemetry tracer provider is registered, so if your app already registers one, add the exporter to it as one more span processor instead and keep the last two statements of the file.

Prompts, replies, tool arguments and tool results are recorded by default. To leave them out, give the call its settings:

```python
from pydantic_ai.models.instrumented import InstrumentationSettings

Agent.instrument_all(InstrumentationSettings(include_content=False))
```

The run is then stored with the same steps, models, timings and token counts. Instructions are left out, messages keep their roles and tool names without their text, tool calls have no arguments or results, and tool definitions are still recorded.

With an Anthropic model, the Anthropic SDK adds a span of its own for every request, without the messages, so each model call would be stored twice. The file sets `ANTHROPIC_OPEN_TELEMETRY=false` unless the variable is already set, and a run then holds Pydantic AI's spans only. The SDK reads the variable when an agent's client is created, which is why the file is imported first. Set it to `true` to keep both.

Set `OTEL_SERVICE_NAME` to rename the service, and `SESSIONIST_OTLP_URL` if the recorder listens somewhere other than `http://127.0.0.1:4318/v1/traces`. The other instrumentation settings are in [Pydantic AI's OpenTelemetry docs](https://pydantic.dev/docs/ai/integrations/logfire/#using-opentelemetry).
