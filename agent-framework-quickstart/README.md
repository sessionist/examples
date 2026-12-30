# Sessionist + Microsoft Agent Framework quickstart

A small [Microsoft Agent Framework](https://learn.microsoft.com/en-us/agent-framework/) agent, in Python, that records every run to [Sessionist](https://www.sessionist.ai) on your machine. One file does it: [`sessionist_otel.py`](sessionist_otel.py).

The agent is a support desk for a kitchen shop. It has one tool, `lookup_order`, and one subagent, `refund_reviewer`, so a single question produces model calls, a tool call and a hand-off. It calls an OpenAI model.

## Run it

Python 3.11 or newer.

```bash
npx sessionist                  # in another terminal: starts the recorder on localhost:4318
cp .env.example .env            # then set OPENAI_API_KEY
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

`python main.py` asks the agent:

> Order A-1002 arrived but I never opened the box. Can I get a refund?

Pass your own question as an argument, for example `python main.py "Where is order A-1003?"`.

## What gets recorded

Verified 2026-12-29 with agent-framework-core 1.29.0, agent-framework-openai 1.19.1, opentelemetry-exporter-otlp-proto-http 1.46.2 and Sessionist 0.2.2. That one question is stored as one run:

- the `support_desk` turn, with the question, the agent's instructions and its two tool definitions, and the `refund_reviewer` turn nested inside the tool call that started it
- four model calls, three by the desk agent and one by the reviewer, each with the instructions and messages that request sent and the reply it got
- the `lookup_order` call with its arguments and the order it returned
- the hand-off to `refund_reviewer`, with the message it was sent and the decision it gave
- for each model call, the model asked for, the model that answered, and its token counts

With Sessionist attached to your coding agent, ask it about the run:

> Why was the refund for A-1002 denied in the last run?

## Add it to your own Agent Framework agent

```bash
pip install opentelemetry-exporter-otlp-proto-http opentelemetry-instrumentation-logging
```

Then copy `sessionist_otel.py` into your project and import it before your agent is built. The file sets five environment variables and calls the framework's `configure_otel_providers()`. To set it up without the file, put the same variables in the environment and make that call once at startup:

```bash
export OTEL_EXPORTER_OTLP_TRACES_ENDPOINT=http://127.0.0.1:4318/v1/traces
export OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf
export OTEL_SERVICE_NAME=my-agent
export ENABLE_SENSITIVE_DATA=true
export ENABLE_MESSAGE_EVENTS=false
```

The framework leaves prompts, replies, tool arguments and tool results out of its telemetry unless `ENABLE_SENSITIVE_DATA` is `true`. With that on it also writes each message a second time, as a log record; `ENABLE_MESSAGE_EVENTS=false` turns the second copy off, and the spans carry everything listed above.

The framework installs no exporter and defaults to gRPC, so the HTTP exporter is a separate install and `OTEL_EXPORTER_OTLP_PROTOCOL` has to say `http/protobuf`. With only the traces endpoint set, it sends traces and nothing else. If your environment also sets `OTEL_EXPORTER_OTLP_ENDPOINT`, the framework sends logs and metrics there as well, and `opentelemetry-instrumentation-logging` is the package it needs to export the logs.

The file sets each variable only when it is not already set, so a value in your environment wins. Set `OTEL_SERVICE_NAME` to rename the service, and `SESSIONIST_OTLP_URL` if the recorder listens somewhere other than `http://127.0.0.1:4318/v1/traces`.

The framework's OpenAI chat client continues each request from the response the API already holds, so a later model call records only the messages added since the one before; the `support_desk` turn records the whole exchange. See [Agent Framework's observability docs](https://learn.microsoft.com/en-us/agent-framework/agents/observability).
