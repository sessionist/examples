import { OTLPHttpProtoTraceExporter } from "@vercel/otel";
import { otelIntegration } from "eve/instrumentation/otel";

// The whole integration: one more OpenTelemetry destination, the Sessionist sink on this machine.
// In development eve records prompts and responses by default, so no trace policy is needed here.
export default otelIntegration({
  traceExporter: new OTLPHttpProtoTraceExporter({
    url: process.env.SESSIONIST_OTLP_URL ?? "http://127.0.0.1:4318/v1/traces",
  }),
});
