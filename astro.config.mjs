import { defineConfig } from "astro/config";
import starlight from "@astrojs/starlight";
import { sidebar } from "./src/sidebar.mjs";
import markdownExport from "./src/integrations/markdown-export.mjs";

const site = "https://docs.gateway.fuseone.io";
const base = "";

export default defineConfig({
  site,
  integrations: [
    markdownExport({ site, base, sidebar }),
    starlight({
      title: "FuseOne API Gateway",
      description:
        "Open source API gateway platform: routing, authentication, rate limiting, GraphQL guards, event APIs and tracing.",
      logo: {
        src: "./src/assets/icon.svg",
        alt: "",
      },
      favicon: "/favicon.svg",
      customCss: [
        "@fontsource-variable/inter",
        "@fontsource-variable/jetbrains-mono",
        "./src/styles/fuseone.css",
      ],
      social: [
        {
          icon: "github",
          label: "GitHub",
          href: "https://github.com/fuseone-io/fuseone-api-gateway",
        },
      ],
      editLink: {
        baseUrl: "https://github.com/fuseone-io/fuseone-api-gateway-docs/edit/main/",
      },
      sidebar,
    }),
  ],
});
