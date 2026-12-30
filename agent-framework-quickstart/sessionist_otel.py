import os

# The whole integration: Agent Framework's own OpenTelemetry spans, sent to the Sessionist sink on this machine.
# The framework takes its telemetry settings from the environment, so this file sets them and then has the
# framework set up the exporter. Import it before the agent is built.
# Each setting is a default: a value already in the environment wins.

# Where the sink listens. With only the traces endpoint set, the framework sends traces and nothing else.
os.environ.setdefault(
    "OTEL_EXPORTER_OTLP_TRACES_ENDPOINT",
    os.environ.get("SESSIONIST_OTLP_URL", "http://127.0.0.1:4318/v1/traces"),
)
# The framework's exporters default to gRPC; the sink takes OTLP over HTTP.
os.environ.setdefault("OTEL_EXPORTER_OTLP_PROTOCOL", "http/protobuf")
# Runs are titled by service name, so give this program one.
os.environ.setdefault("OTEL_SERVICE_NAME", "agent-framework-quickstart")
# The framework leaves prompts, replies, tool arguments and tool results out of its spans unless this is on.
os.environ.setdefault("ENABLE_SENSITIVE_DATA", "true")
# The spans carry the messages; this turns off the second copy the framework writes as log records.
os.environ.setdefault("ENABLE_MESSAGE_EVENTS", "false")

from agent_framework.observability import configure_otel_providers  # noqa: E402

# Builds the exporter and registers the tracer provider, which sends what it still holds when the program exits.
configure_otel_providers()
