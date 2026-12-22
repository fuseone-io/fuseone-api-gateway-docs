/** Site navigation, shared by Starlight and the Markdown export. */
export const sidebar = [
  {
    label: "Start here",
    items: [
      { label: "What is FuseOne API Gateway?", slug: "start/what-is-fuseone-api-gateway" },
      { label: "Quick start", slug: "start/quick-start" },
      { label: "Architecture", slug: "start/architecture" },
    ],
  },
  {
    label: "Install",
    items: [
      { label: "Docker Compose", slug: "install/docker-compose" },
      { label: "Install with Helm", slug: "install/helm" },
      { label: "Upgrading", slug: "install/upgrading" },
    ],
  },
  {
    label: "Security",
    items: [
      { label: "Secure deployment model", slug: "security/deployment-model" },
      { label: "Hardening checklist", slug: "security/hardening" },
    ],
  },
  {
    label: "FuseOne plugins",
    items: [
      { label: "Overview", slug: "plugins" },
      { label: "threat-protection", slug: "plugins/threat-protection" },
      { label: "data-masking", slug: "plugins/data-masking" },
      { label: "http-callout", slug: "plugins/http-callout" },
      { label: "api-composition", slug: "plugins/api-composition" },
      { label: "GraphQL guards", slug: "plugins/graphql" },
      { label: "Tracing plugins", slug: "plugins/tracing" },
      { label: "oidc-jwt", slug: "plugins/oidc-jwt" },
    ],
  },
  {
    label: "AI gateway",
    badge: { text: "fuseone-gw", variant: "note" },
    items: [
      { label: "What is the AI gateway?", slug: "ai-gateway" },
      { label: "Quick start", slug: "ai-gateway/quick-start" },
      { label: "Guardrails", slug: "ai-gateway/guardrails" },
      { label: "Caching answers", slug: "ai-gateway/caching" },
      { label: "Retrieval (RAG)", slug: "ai-gateway/rag" },
      { label: "Recipes", slug: "ai-gateway/recipes" },
      { label: "Plugin reference", slug: "ai-gateway/reference" },
    ],
  },
  {
    label: "Event Gateway",
    items: [{ label: "Kafka and NATS as APIs", slug: "event-gateway" }],
  },
  {
    label: "Observability",
    items: [{ label: "Traces and metrics", slug: "observability" }],
  },
  {
    label: "fuseone-gw",
    badge: { text: "Experimental", variant: "caution" },
    items: [
      { label: "Overview", slug: "fuseone-gw" },
      { label: "TLS and post-quantum", slug: "fuseone-gw/tls" },
      { label: "Load balancing", slug: "fuseone-gw/load-balancing" },
      { label: "Health checks and retries", slug: "fuseone-gw/health-checks" },
      { label: "Response cache", slug: "fuseone-gw/response-cache" },
      { label: "gRPC", slug: "fuseone-gw/grpc" },
      { label: "gRPC-Web", slug: "fuseone-gw/grpc-web" },
      { label: "gRPC transcoding", slug: "fuseone-gw/grpc-transcode" },
      { label: "Stream proxy (TCP and UDP)", slug: "fuseone-gw/stream-proxy" },
      { label: "Syslog logging", slug: "fuseone-gw/syslog" },
      { label: "Log store", slug: "fuseone-gw/log-store" },
      { label: "Plugin support", slug: "fuseone-gw/plugins" },
      { label: "Differences from APISIX", slug: "fuseone-gw/differences" },
    ],
  },
];
