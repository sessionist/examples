# Sessionist + OpenAI Agents SDK quickstart

A small [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) agent that records every run to [Sessionist](https://www.sessionist.ai) on your machine. One file does it: [`sessionist_otel.py`](sessionist_otel.py).

The agent is a support desk for a kitchen shop. It has one tool, `lookup_order`, and one subagent, `refund_reviewer`, which the desk agent calls as a tool, so a single question produces model calls, a tool call and a subagent run. It calls an OpenAI model.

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

Verified 2026-12-29 with openai-agents 0.30.0, opentelemetry-instrumentation-genai-openai-agents 1.4b0, opentelemetry-instrumentation-genai-openai 1.4b0 and Sessionist 0.2.2. That one question is stored as one run:

- the workflow span around the run, the `support_desk` turn inside it, and the `refund_reviewer` turn nested inside the tool call that started it
- four model calls, three by the desk agent and one by the reviewer, each with the system instructions and messages it was sent, the tool definitions where the agent has tools, and the reply it gave
- the `lookup_order` call with its arguments and the order it returned
- the call to `refund_reviewer`, with the message it was sent and the decision it gave
- for each model call, the model asked for, the model that answered and its token counts; each agent's turn carries the token totals of its own model calls

With Sessionist attached to your coding agent, ask it about the run:

> Why was the refund for A-1002 denied in the last run?

## Add it to your own Agents SDK program

```bash
pip install opentelemetry-instrumentation-genai-openai-agents opentelemetry-instrumentation-genai-openai opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
```

Then copy `sessionist_otel.py` into your project and import it before your first run. If your app already sets an OpenTelemetry tracer provider, add the exporter to it as one more span processor and pass that provider to the two `instrument()` calls.

Both instrumentation packages are beta releases, and `requirements.txt` keeps them on the 1.4 line this example was verified with. The first records the workflow, each agent's turn and each tool call from the Agents SDK. The second records the model calls, from the `openai` client: a model the SDK reaches through that client is recorded, as a model given by name is here.

The instrumentation leaves prompts and replies out of its spans unless `OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT` is set when `instrument()` runs. `sessionist_otel.py` sets it to `SPAN_ONLY` when the environment has not set it. See the [instrumentation's own page](https://github.com/open-telemetry/opentelemetry-python-genai/tree/main/instrumentation/opentelemetry-instrumentation-genai-openai-agents).

The Agents SDK's own tracing, which uploads traces to OpenAI, keeps working beside this. To turn that upload off, pass `disable_openai_trace_export=True` to `OpenAIAgentsInstrumentor().instrument()` or set `OTEL_PYTHON_OPENAI_AGENTS_DISABLE_TRACE_EXPORT=true`.

No conversation id is sent, so Sessionist groups runs by service name and time. `sessionist_otel.py` names the service `openai-agents-quickstart`; set `OTEL_SERVICE_NAME` to change it, and `SESSIONIST_OTLP_URL` if the recorder listens somewhere other than `http://127.0.0.1:4318/v1/traces`.
