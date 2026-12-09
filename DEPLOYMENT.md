# Deployment guide

This repository already contains a deployment implementation and a detailed operator specification. Start with [`docs/OPERATOR_GUIDE.md`](docs/OPERATOR_GUIDE.md), [`docs/cicd/SPEC.md`](docs/cicd/SPEC.md), and [`docs/cicd/RELEASING.md`](docs/cicd/RELEASING.md).

## Release and package pipeline

A SemVer tag triggers the existing release workflow. It runs reusable CI, builds and publishes the backend image to GHCR, and attaches the frontend archive to a GitHub Release.

## Host deployment

The existing manual SSH workflow supports the Compose-based Linux host strategy. Before using it, configure:

- GitHub Environments named `staging` and `production`
- `DEPLOY_HOST`, `DEPLOY_USER`, `DEPLOY_DIR`, and `PUBLIC_API_URL` environment variables
- `DEPLOY_SSH_KEY` and `DEPLOY_KNOWN_HOSTS` environment secrets
- required reviewers for the production environment
- a tested host backup and restore procedure

Deploy to staging first. Verify migrations, the health endpoint, and core training workflows before approving production. Roll back application images separately from database schema; database restoration is a human decision.

The workflow does not provision a server, configure DNS/TLS, or create GitHub Environments and secrets. Those remain operator responsibilities.

## Frontend dependency blocker (identified 2026-12-09)

The current frontend lockfile is not installable with strict npm peer-dependency resolution:

- `@vitejs/plugin-react@6.3.0` declares a Vite 8 peer requirement, while the project pins Vite 5.4.x.
- `react-dom@19.3.1` declares a React 19.3.1 peer requirement, while the project pins React 18.3.1.

The frontend CI and GitHub Pages build therefore fail at `npm ci` before tests or compilation. Do not hide this with `--force` or `--legacy-peer-deps`. Align the React and React DOM major/minor versions, select a React plugin compatible with the chosen Vite major (or upgrade Vite and Vitest together), regenerate `frontend/package-lock.json`, and rerun the frontend test/build and Pages workflows before creating a release.

