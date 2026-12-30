import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.genai.openai import OpenAIInstrumentor
from opentelemetry.instrumentation.genai.openai_agents import OpenAIAgentsInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

# The whole integration: OpenTelemetry's own instrumentation of the Agents SDK and of the openai client,
# sent to the Sessionist sink on this machine. Import this file before the first run.
provider = TracerProvider(
    # Runs are titled by service name, so give this program one.
    resource=Resource.create({"service.name": os.environ.get("OTEL_SERVICE_NAME", "openai-agents-quickstart")}),
)
provider.add_span_processor(
    # The provider sends whatever is still buffered when the program exits.
    BatchSpanProcessor(
        OTLPSpanExporter(endpoint=os.environ.get("SESSIONIST_OTLP_URL", "http://127.0.0.1:4318/v1/traces")),
    )
)
trace.set_tracer_provider(provider)

# The instrumentation reads this once, when it starts, and leaves prompts and replies out of its spans without it.
os.environ.setdefault("OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT", "SPAN_ONLY")

# Model calls are recorded from the openai client; the workflow, the agents' turns and the tool calls from the Agents SDK.
OpenAIInstrumentor().instrument(tracer_provider=provider)
OpenAIAgentsInstrumentor().instrument(tracer_provider=provider)
