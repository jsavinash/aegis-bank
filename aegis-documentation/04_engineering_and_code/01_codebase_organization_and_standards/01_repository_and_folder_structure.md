# Repository and Folder Structure (Nx Polyglot Monorepo)

> **Coverage:** features → components in [`../../03_system_and_architecture/01_requirements_and_capacity_estimation/06_feature_traceability.md`](../../03_system_and_architecture/01_requirements_and_capacity_estimation/06_feature_traceability.md); languages/frameworks in [`04_language_and_framework_mapping.md`](./04_language_and_framework_mapping.md).
>
> Aegis is a **polyglot Nx monorepo** (`polygot-starter-kit`). Java (Gradle composite build), Python (uv workspace), and TypeScript (pnpm workspace) each keep their native layout; Nx unifies them into one task graph, cache, and `affected` pipeline.

## Root layout

```text
polygot-starter-kit/
├── nx.json / package.json / pnpm-lock.yaml / pnpm-workspace.yaml / turbo.json
├── tsconfig.json / eslint.config.ts / vitest.config.ts / vitest.workspace.ts
├── pyproject.toml / uv.lock / .python-version / noxfile.py / mkdocs.yml
├── settings.gradle.kts / build.gradle.kts / gradle.properties / gradlew
├── apps/            # per-language apps (see sections)
├── packages/        # TS shared packages (core, ui, ws-protocol)
├── libs/            # shared libs (contracts, mcp-core, shared)
├── shared/          # cross-language shared code
├── platforms/       # Gradle BOMs (spring-boot)
├── build-logic/     # Gradle convention plugins
├── db/ config/ infra/ docs/ scripts/   # infra/k8s = full K8s manifests (kind); Dockerfile.* per app
├── Dockerfile.aegis / Dockerfile.api / Dockerfile.mcp / docker-compose.yml
└── main.py / Makefile / QUICKSTART.md / CHANGELOG.md
```

---

## Java — Spring Boot + Gradle (composite build)

```text
apps/micro-services/<service>/   # 12 services (see below)
shared/{configurations,constants,entities,enums,utility}/
build-logic/convention-plugins/  # com.aegis.buildlogic.* (spring-boot-application, java-base, testing, code-quality)
platforms/spring-boot/           # BOM
gradle/libs.versions.toml        # version catalog
config/{checkstyle,detekt,pmd}/
```

**Implemented services (27):** `accounts`, `payments`, `cards`, `billpay`, `lending`, `wealth`, `insights`, `credit`, `security`, `business`, `treasury`, `api-gateway`, `openbanking`, `notifications`, `documents`, `rewards`, `insurance`, `kids`, `privatebanking`, `sustainability`, `digitalassets`, `merchant`, `wallets`, `inclusion`, `specialty`, `superapp`, `emerging`.

- Each service follows the pattern `domain/` (value objects + state machine), `error/` (typed errors → RFC 7807), `command/`, `web/` (immutable views), `<Entity>Service` (per-entity `ReentrantLock` + idempotency), `<Entity>Controller` (thin REST).
- **API Gateway** (`api-gateway`): reverse proxy (`/api/{service}/**`), bearer-auth filter, token-bucket rate limiter, Actuator/OTel, plus `EventBus`/`Persistence` abstractions (in-memory drop-ins for Kafka/Postgres).
- **Deployment:** `infra/k8s/` holds the full Kubernetes manifests (namespace, per-service Deployment+Service, gateway, aegis, api, data-platform CronJob, ingress, kustomization). `scripts/k8s-deploy.sh` builds images (multi-stage `Dockerfile.java`/`Dockerfile.aegis`/`Dockerfile.api`/`Dockerfile.data-platform`) and deploys to a local kind cluster — see `docs/DEPLOY-KUBERNETES.md`.
- Convention plugins auto-apply Spotless/Checkstyle/Detekt/PMD/JaCoCo + git hooks.
- Quality gates: JaCoCo 80% line / 60% branch / 70% method / 80% class.
- Build: `./gradlew build` (auto-installs hooks); `./gradlew qualityCheck|qualityFix`.

---

## Python — uv workspace

```text
apps/aegis/            # AI risk & compliance plane (FastAPI)
apps/aegis-mcp/        # MCP tool server (fraud/AML/KYC tools)
apps/data-platform/    # pipelines + feature store
libs/shared/           # Pydantic DTOs, contracts, utils
pyproject.toml         # single source of Python versions (uv workspace)
noxfile.py / mkdocs.yml / main.py
```

**`apps/aegis` modules:** `models/` (`value_objects`, `enums`, `entities`), `strategies/` (`risk_strategy`, `model_router`), `services/` (`fraud_service`, `aml_service`, `kyc_service`, `case_service`), `api/` (FastAPI routers `fraud`, `aml`, `cases`, `kyc`), `exceptions/`, `app.py` (`create_app()`).

- `[tool.uv.workspace] members = ["apps/*", "libs/*"]`; `uv sync --all-packages`.
- Quality: `make lint|format|typecheck|test|quality-check` (ruff + mypy strict + pytest).

---

## MCP — reusable core + deployable server

```text
apps/aegis-mcp/src/mcp_aegis/{server.py, cli.py, http_app.py, features/tools.py}
libs/mcp-core/src/mcp_core/   # config, auth, lifecycle, logging, transport security
```

- Transports: stdio + Streamable HTTP (`/mcp`); OAuth RFC 7662 + host allowlist (fail-closed).
- Tools: `fraud_score`, `aml_triage`, `kyc_transition` (registered via `MCPServer.tool()`).

---

## TypeScript — pnpm workspace

```text
apps/app/           # React 19 + TanStack Router (customer)
apps/web/           # Astro marketing
apps/api/           # Hono BFF (accounts/payments/summary) + store
apps/email/         # React Email templates
apps/ops-console/   # ops console
apps/mobile/        # React Native
packages/core/      # shared types + utils (Money)
packages/ui/        # shadcn/ui components
packages/ws-protocol/
db/                 # Drizzle schema, migrations, seed
```

- Package manager: **pnpm** (`pnpm install`); task runner: Nx.
- Test: Vitest; lint/format: ESLint + Prettier.

---

## Nx integration

```jsonc
// nx.json
{ "plugins": ["@nx/js", "@nx/next", "@nx/react-native", "@nx/node", "@nx/gradle", "@nxlv/python"] }
```

- **Inferred tasks** from each manifest (`build.gradle.kts`, `pyproject.toml`, `package.json`).
- `targetDefaults`: `build`/`test`/`typecheck` with `dependsOn: ["^build"]`, `cache: true`.
- `nx run-many -t build`, `nx affected -t test`, `nx graph`; Nx Cloud remote cache + DTE.
- **Module boundaries** via tags: `scope:web|app|service|lib`, `platform:ts|java|python`.

## Setup

```bash
npx nx@latest init
nx add @nx/gradle @nxlv/python
pnpm install
uv sync --all-packages
./gradlew build
bash scripts/install-hooks.sh
nx graph
```