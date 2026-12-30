import { OpenTelemetry } from "@ai-sdk/otel";
import { OTLPTraceExporter } from "@opentelemetry/exporter-trace-otlp-proto";
import { resourceFromAttributes } from "@opentelemetry/resources";
import { BatchSpanProcessor, NodeTracerProvider } from "@opentelemetry/sdk-trace-node";
import { registerTelemetry } from "ai";

// The whole integration: the AI SDK's OpenTelemetry spans, sent to the Sessionist sink on this machine.
// The AI SDK records prompts and responses by default once an integration is registered.
const provider = new NodeTracerProvider({
  // Runs are grouped by service name, so give this program one.
  resource: resourceFromAttributes({ "service.name": process.env.OTEL_SERVICE_NAME ?? "ai-sdk-quickstart" }),
  spanProcessors: [
    new BatchSpanProcessor(
      new OTLPTraceExporter({
        url: process.env.SESSIONIST_OTLP_URL ?? "http://127.0.0.1:4318/v1/traces",
      }),
    ),
  ],
});
provider.register();
registerTelemetry(new OpenTelemetry());

// A script ends as soon as its work is done, so send what is still buffered before it does.
process.once("beforeExit", () => {
  void provider.shutdown();
});
