---
name: superset-local-smoke-test
description: How to bring up Apache Superset locally (Docker) for end-to-end smoke testing and how to build/test the three JS packages, including node/npm version requirements and known environment gotchas.
---

# Smoke-testing Apache Superset locally

Use this when you need a *running* Superset (login, dashboards, charts, SQL Lab) to validate a
change — especially dependency bumps, where "it installs and boots" is the main signal.

## Node / npm version matters

The repo's `engines` require **node ^24.16 / npm ^11.13**. On node 20 / npm 10, `npm ci` silently
skips optional platform binaries (e.g. `@rolldown/binding-linux-x64-gnu`, whose own engines need
node ≥20.19/22.12), and `vitest` then dies at startup with:

```
Error: Cannot find native binding … Cannot find module '@rolldown/binding-linux-x64-gnu'
```

That is an environment problem, not a lockfile problem. Fix it with:

```bash
source ~/.nvm/nvm.sh && nvm use 24     # v24.x
```

Also regenerate lockfiles only with npm 11.13+, otherwise `libc` platform metadata is stripped
from optional deps.

## Building the frontend

```bash
source ~/.nvm/nvm.sh && nvm use 24
cd superset-frontend && npm ci && npm run build     # ~75 s webpack, needs ~8 GB node heap
```

Gotcha: `webpack.config.js` pulls in `simple-zstd`, which shells out to the **zstd CLI**. If the
host lacks it the build fails before compiling with `Can not access zstd! Is it installed?`.
Install it first: `sudo apt-get install -y zstd`.

`superset-websocket` and `superset-embedded-sdk` are quick: `npm ci && npm run build && npm test`.

## Getting a running Superset (Docker)

The dev image is the one that installs `requirements/development.txt` (see `Dockerfile`, the
`FROM python-common AS dev` stage), so build that target when testing Python dependency changes:

```bash
DOCKER_BUILDKIT=1 docker build --target dev -t superset-dev:test .
```

The dev image already contains prebuilt frontend assets at `/app/superset/static/assets`.

Bring up the supporting services and initialize the metadata DB + examples:

```bash
docker compose -f docker-compose.yml up -d db redis superset-init
docker logs superset-superset-init-1 | tail   # expect "Init Step 4/4 [Complete] -- Loading examples"
```

### Known trap: the compose `superset` service can crash-loop

`docker/docker-bootstrap.sh` re-runs `uv pip install -e .` / `-e .[postgres]` at container start
*without* the constraint files, which can re-resolve pinned packages (observed: numpy upgraded past
1.x, then boot fails with `AttributeError: module 'numpy' has no attribute 'product'` from
`superset/utils/pandas_postprocessing/utils.py`). This is unrelated to most PRs.

Workaround — run the server entrypoint directly from the built image, skipping the bootstrap:

```bash
docker run -d --name superset-app --network superset_default \
  --env-file docker/.env \
  -e SUPERSET_APP_ROOT=/ -e DEV_MODE=false -e FLASK_APP="superset.app:create_app()" \
  -p 8088:8088 -u root \
  -v "$PWD/docker:/app/docker" \
  superset-dev:test bash /app/docker/entrypoints/run-server.sh
```

Two details that will bite you:
- `docker/.env` sets `SUPERSET_APP_ROOT="/"` **with literal quotes**; when passed via `--env-file`
  every route becomes `/""/...` and you get 404 on `/health` and `/login/`. Override it with
  `-e SUPERSET_APP_ROOT=/`.
- The image does not contain `docker/pythonpath_dev/superset_config.py`, so without the
  `-v $PWD/docker:/app/docker` mount Superset falls back to SQLite and `/login/` 500s with
  `no such table: themes`. Mount it, and invoke the entrypoint via `bash` (the host copy may not be
  executable).

Verify: `curl -s localhost:8088/health` → `OK`, then log in at http://localhost:8088/login/ with
**admin / admin**.

## Golden-path UI checks

- Dashboards → "USA Births Names" (`/dashboard/births/`) — charts should render real data.
- Charts → "Most Populated Countries" (`/explore/?slice_id=101`) — table with ~214 rows.
- SQL Lab (`/sqllab/`) — the `examples` (postgresql) connection is preselected; run
  `SELECT count(*) AS n FROM public.birth_names;` → expect `75691` with the standard examples load.

## Devin Secrets Needed

None. Superset admin credentials are the local defaults (admin/admin) created by `superset-init`.
