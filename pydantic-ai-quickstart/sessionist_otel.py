import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from pydantic_ai import Agent

# The whole integration: Pydantic AI's own OpenTelemetry spans, sent to the Sessionist sink on this machine.
# Import this file first, before the agents are created.
provider = TracerProvider(
    # Runs are titled by service name, so give this program one.
    resource=Resource.create({"service.name": os.environ.get("OTEL_SERVICE_NAME", "pydantic-ai-quickstart")}),
)
provider.add_span_processor(
    # Spans leave in batches. The provider sends the last batch when the program exits.
    BatchSpanProcessor(
        OTLPSpanExporter(endpoint=os.environ.get("SESSIONIST_OTLP_URL", "http://127.0.0.1:4318/v1/traces")),
    )
)
trace.set_tracer_provider(provider)

# Every agent records its runs on the registered provider: prompts, replies, tool arguments and tool results.
Agent.instrument_all()

# With an Anthropic model, the Anthropic SDK adds a span of its own for each request, without the messages.
# Pydantic AI's span for the same model call has them, so the SDK's are left out unless the environment
# already says otherwise. The SDK reads this variable when an agent's client is created.
os.environ.setdefault("ANTHROPIC_OPEN_TELEMETRY", "false")
