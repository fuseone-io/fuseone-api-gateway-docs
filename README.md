<p align="center">
  <img alt="FuseOne API Gateway" src="src/assets/icon.svg" width="120">
</p>

<h1 align="center">FuseOne API Gateway documentation</h1>

<p align="center">
  <a href="https://docs.gateway.fuseone.io/">docs.gateway.fuseone.io</a> ·
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-0f5fb8"></a>
</p>

Source of the [FuseOne API Gateway](https://github.com/fuseone-io/fuseone-api-gateway)
documentation site, built with [Astro](https://astro.build) and
[Starlight](https://starlight.astro.build).

## Develop

```bash
pnpm install
pnpm dev      # http://localhost:4321
pnpm build    # static site in dist/
```

Pages are in `src/content/docs/`; the navigation is in `src/sidebar.mjs`. The build also
writes every page as Markdown (`<page>/index.md`) and a `sitemap.md`, for AI tools.

## Deploy

The site runs on Cloudflare Workers as static assets (`wrangler.jsonc`). Workers Builds
deploys it through the Git integration: every push to `main` goes to production. The
Worker's build settings are:

| Setting | Value |
| --- | --- |
| Build command | `pnpm build` |
| Deploy command | `npx wrangler deploy` |
| Environment variable | `PNPM_VERSION=10.34.6` |

The `Docs` workflow checks that the site builds on every pull request.

## License

The code is under the [MIT license](LICENSE). The documentation content under
`src/content/` is under [CC BY 4.0](LICENSE-docs).
