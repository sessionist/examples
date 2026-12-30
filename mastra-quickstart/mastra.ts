import { Mastra } from "@mastra/core";
import { Observability } from "@mastra/observability";
import { OtelExporter } from "@mastra/otel-exporter";
import { refundReviewer, supportDesk } from "./agent.ts";

export const mastra = new Mastra({
  agents: { support_desk: supportDesk, refund_reviewer: refundReviewer },
  // The whole integration: Mastra's OpenTelemetry exporter, sending every run to the Sessionist sink on this machine.
  // Mastra records prompts, replies, tool arguments and tool results by default.
  observability: new Observability({
    configs: {
      otel: {
        // Runs are grouped by service name, so give this program one.
        serviceName: process.env.OTEL_SERVICE_NAME ?? "mastra-quickstart",
        exporters: [
          new OtelExporter({
            provider: {
              custom: { endpoint: process.env.SESSIONIST_OTLP_URL ?? "http://127.0.0.1:4318/v1/traces" },
            },
          }),
        ],
      },
    },
  }),
});
