import os

from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

# The whole integration: the Anthropic SDK's own OpenTelemetry spans, sent to the Sessionist sink on this machine.
# The SDK uses whichever tracer provider is registered, so import this file before the first Claude call.
provider = TracerProvider(
    # Runs are titled by service name, so give this program one.
    resource=Resource.create({"service.name": os.environ.get("OTEL_SERVICE_NAME", "claude-api-quickstart")}),
)
provider.add_span_processor(
    BatchSpanProcessor(
        OTLPSpanExporter(endpoint=os.environ.get("SESSIONIST_OTLP_URL", "http://127.0.0.1:4318/v1/traces")),
    )
)
trace.set_tracer_provider(provider)
