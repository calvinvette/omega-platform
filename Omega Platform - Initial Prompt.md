# Omega Platform — Initial Prompt

Develop the master specification, individual project specifications and phased build plans for an open-source platform for document and data analysis and visualization. Use BMAD and Superpowers where helpful. Describe what an analyst, operator or developer can accomplish, how the projects work together, and how to prove that each increment works. Distinguish existing behavior, agreed requirements, proposals and unresolved choices. Cite repository paths for implementation claims.

Treat named technologies as preferred defaults. When several candidates are listed, keep the choice open. Before replacing a default, document the problem, evidence, benefits, trade-offs and migration cost compared with keeping it. Obtain my explicit approval before adopting a replacement.

## Product and repositories

Omega Platform is the working name. Use the British pronunciation /oh' muh gah/ as God, the King, and The Doctor intended. [Omega](https://www.doctorwho.tv/characters/omega) first appeared in [The Three Doctors, Season 10, 1972–73](https://www.doctorwho.tv/news-and-features/10-things-you-need-to-know-about-season-10). Keep the product and trademark check open before broad promotion. [Megasys](https://www.megasys.net/solutions) uses the same name in finance. Our financial application will have its own name and use Omega Platform as its foundation.

The parent `~/workspace/omega-platform` coordinates the following independently versioned repositories through Git submodules. Use MIT for the parent and the six new public repositories under `calvinvette`. Preserve existing repository and dependency licenses.

| Repository | Responsibility |
|---|---|
| `omega-stack` | Existing infrastructure, data services, branch management and deployment tooling |
| `omega-core` | Shared backend services, identity, access control, registry, Notifications Hub, pipeline events and client contracts |
| `omega-hostui` | HostUI, mobile apps, shared visualizations and the initial pipeline visualizer |
| `omega-cli` | Extensible command-line interface and terminal console |
| `omega-factory` | AI-assisted software development, review, CI/CD and development environments |
| `omega-court-research` | Separately delivered Court Research solution |
| `omega-message-analysis` | Separately delivered Message Analysis solution |

The platform must also serve future applications in anti-money-laundering analysis, quantitative finance across equities, options and futures, industrial manufacturing, agriculture and AI-driven robotic aquaponics. Keep domain rules in solutions.

## Independent solutions and discovery

Deliver both reference workflows. Court Research lets an analyst follow a court search through capture, document processing and review, filter cases and trace findings to original evidence. Distinguish partial coverage from a completed search with no matches. Message Analysis imports communications, filters by participant and presents related worklists, timelines and graphs. Each solution must install, run, update and unload independently of the other.

When both are installed, they must discover each other and expose compatible actions. For example, Court Research can open a related participant and time range in Message Analysis. Pass references and recheck authorization in the destination workspace. Keep evidence and message bodies out of discovery events. Losing the other solution must leave standalone features usable.

Use the dynamic registration API and the Kafka-backed Notifications Hub together. Register asynchronously on load and unregister asynchronously on unload through the Hub. Cover late subscribers, duplicate or stale events, restarts and crashes without a clean unload. Evaluate the Hub for other interactions. Keep machine registration independent of human notification preferences. Registration alone never grants execution or data access.

`~/workspace/pattern-of-behaviour-legal` is an independent source of workflow examples and existing infrastructure history. Adapt Pattern of Behaviour Legal to Omega **after the platform is complete**. Keep its code, research data and private configuration separate from these public projects.

## Identity, security and distribution

Start with one organization per installation and isolated matters or workspaces. Enforce access across UI components, backend services, proxies, links, saved views, exports, agents, logs and telemetry. Support upstream SSO, platform and solution role mappings, delegated administration and IAM enforcement beneath RBAC. Bootstrap a Platform Administrator by upstream principal or group ID.

Support opt-in profile discoverability, upstream synchronization of avatar, name, email and birthday, account linking across Google, GitHub, Apple, LinkedIn and Facebook, and SCIM for enterprise users. Solutions support WebMCP.

For the first release, run only operator-approved packages from the registry. Apply this to web, mobile, CLI and installation hooks. Users can share and optionally monetize pipelines and data streams. Third-party solutions and data retain their chosen licenses. Make our supplied solutions, agents, components, pipelines and publishable example datasets open source. Keep actual case material private.

## HostUI and linked views

Build the micro-frontend shell in TypeScript with Node.js 26 and React. Provide first-class Angular support and allow community support for JavaScript, jQuery, Vue, Svelte and other frameworks. HostUI proxies authorized backend requests. Respect browser light and dark preferences unless the user overrides them. Use Capacitor for iOS and Android phones and tablets. Support touch, keyboard and mouse.

Allow multiple simultaneous views, shared selections and synchronized time ranges. Support operator-approved user-supplied components. Include the following shared views.

- **Worklist.** Multi-column sorting and filtering, column visibility and pagination. Save, edit, delete and share views under RBAC, including page size, current page, filters, sorting and column configuration.
- **Graph.** Select one or more entities in 3D and open their related records in a worklist, calendar or timeline.
- **Calendar and timeline.** Switch between views or use them side by side with linked ranges. Offer month and year selectors and one-, three- and twelve-month calendars. Support horizontal or vertical timelines, range limits, multiple timescales, summaries and interleaved or separate columns for texts, emails, voicemail, calls, appointments, incidents and holidays.
- **Message replay and maps.** Step to the next message or animate a conversation. Show pins, markers, areas and movement over time on Google Maps using PostGIS data. Synchronize locations with communications and distinguish observed locations from estimates.
- **Spreadsheet and presentation content.** Embed XLSX viewing and editing. Preserve the Google Slides integration request and clarify whether Google Sheets is also needed.
- **3D and floorplans.** Provide a general Three.js view with TypeScript bindings. Draw 2D floorplans, mark movements at timestamps or events, and synchronize 2D, isometric and shaded 3D reconstructions. Consider YOLO or RuVet input and export for later rendering in ComfyUI, Blender, Daz3D or similar tools.
- **Playback.** Provide start, stop, rewind, return to start, seek backward or forward to a timestamp, fast-forward and speed controls across linked views.

## Pipelines, errors and observability

Start the pipeline visualizer in HostUI. Show the searches that were triggered, the documents downloaded for each search, which documents have been processed and which are complete. Preserve partial, failed and retried work. Provide a filterable error-log worklist that links an issue to its search, document, run and task when applicable. Let authorized users receive pipeline issue notifications through the Hub and Kafka.

Evaluate [Airflow’s existing Grid, Graph and task views](https://airflow.apache.org/docs/apache-airflow/2.11.0/ui.html) for reuse and authorized drill-down. Supply missing document-level detail in HostUI. Consider separate solution packaging later if warranted.

Use OpenTelemetry, Grafana, Prometheus, Kafka and PostgreSQL for logging and observability. Correlate events, logs, metrics and traces across services and solutions. Specify retention, redaction, access controls and failure behavior. Keep user-facing progress reliable even when telemetry is delayed or sampled.

## Data services and clients

Build on `omega-stack`, originally extracted from the legal application. It includes PostgreSQL with PostGIS and pgvector, Neo4j, Kafka, Spark, Airflow, RustFS for S3 storage, MLflow, Unity Catalog, Delta Lake, Delta Sharing, OpenSharing Server, lakeFS and Spark Declarative Pipelines. Use the existing Neon-based native PostgreSQL copy-on-write branching with RustFS and paired lakeFS branches. Distinguish this from the logical dump and restore path. Specify which state follows a Git-associated branch and how recovery works.

Ingest documents and datasets through type-specific workflows. Support one or more medallion pipelines per input for engineering and analysis. Support GraphRAG with document, table and other chunking strategies, initially using one default embedding model with room for more. Store and serve models, track experiments, support assisted analysis and run background acquisition, processing and training.

Generate and publish version-aligned Java, Python, TypeScript, Rust and Go clients with CLI support for each service when its REST contract changes. Include a Python client wrapper for the requested MCP2 integration and verify the intended interface before implementation.

## Notifications, CLI and Factory

The Notifications Hub supports user-selected email, Teams, Slack, Telegram and Discord delivery through plugins. Evaluate reuse of OpenClaw communication plugins. Cover builds, commits, PRs, deployments, downtime, security incidents, pipeline outcomes and data access requests.

`omega-cli` provides start, stop, restart, status and logs for core components and solutions through a common plugin model. Support `omega-cli hostui logs -f`. In watch mode, adapt menus and submenus to available terminal columns and respond to `SIGWINCH`. Use a vertical core menu when the top-level menu no longer fits.

Hindsight Local Memory (HLM) is an independent project at `~/workspace/hindsight-local-memory`, useful inside and outside Omega. Keep Omega-specific integrations in Omega. Assess other uses separately. Keep private case content out of shared engineering memory.

Omega Factory supports AI-DLC workflows using AGENTS.md, skills, MCPs, HLM and Gortex, with team, division and enterprise sharing through a Lakebase. Agents can review, propose changes, run checks, open PRs and notify. **Humans merge and deploy.** Support read-only agents, SAST, DAST, secret detection, configuration review and deployment advice. Evaluate GitHub or GitLab with Jenkins, Sonatype Nexus OSS and Argo CD. Provide devcontainers for Codex, Copilot, OpenCode, Pi, oh-my-pi and VS Code with shared tools and coding model settings. Evaluate [Plane](https://plane.so/), [OpenProject](https://www.openproject.org/) and [Odoo](https://www.odoo.com/) for Agile integration, with Plane and OpenProject preferred.

## Deployment and deliverables

Support a single developer machine, self-hosted environments and Kubernetes on GCP, AWS and RKE2. Use registry-validated packages for platform modules and solutions, with backend services, HostUI extensions, settings and reviewed Bash pre- and post-installation hooks. Support Fail2ban at the external proxy with Redis for shared runtime state and asynchronous persistence to PostgreSQL.

Produce a master specification and a testable build plan for each repository. Define shared interfaces, dependencies, security boundaries, failure recovery, acceptance examples and release checks. Show how each solution works alone, how the two cooperate, and what constitutes platform completion before the later Pattern of Behaviour Legal adaptation. Record open details without silently replacing agreed choices.
