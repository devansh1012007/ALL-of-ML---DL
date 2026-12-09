# ALL-of-ML — Machine Learning Workbench

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

[![CI](https://github.com/devansh1012007/ALL-of-ML---DL/actions/workflows/ci.yml/badge.svg)](https://github.com/devansh1012007/ALL-of-ML---DL/actions/workflows/ci.yml)
[![Release workflow](https://github.com/devansh1012007/ALL-of-ML---DL/actions/workflows/.github/workflows/release.yml/badge.svg)](https://github.com/devansh1012007/ALL-of-ML---DL/actions/workflows/.github/workflows/release.yml)

A web application for **training, comparing, and querying machine-learning models** through a guided interface. Users select a dataset, model, and training mode; the backend manages training work and the frontend presents run status, results, and prediction workflows.

The project is designed as an end-to-end ML application rather than a collection of notebooks: a browser interface, FastAPI backend, persistent data layer, and a separate worker process.

## Product capabilities

- Select from the model catalogue and built-in example datasets.
- Launch training runs through the application rather than running scripts manually.
- Compare a trained model against a simple baseline.
- Inspect run status and use trained models for predictions.
- Keep model capability descriptions and supported use cases explicit in the [model catalogue](docs/MODEL_TIERS.md).

## API documentation preview

This capture is generated from the live FastAPI backend's OpenAPI schema. It shows the actual endpoint catalogue exposed by the running service; it is not a screenshot of the separate React frontend.

![ALL-of-ML live backend API reference](docs/screenshots/api-docs.png)

## Application architecture

```mermaid
flowchart LR
    USER["User"] --> UI["React + Vite frontend"]
    UI --> API["FastAPI backend"]
    API --> DB["PostgreSQL / application database"]
    API --> QUEUE["Persistent training-job queue"]
    QUEUE --> WORKER["Independent training worker"]
    WORKER --> ARTIFACTS["Model artifacts and run results"]
    ARTIFACTS --> API
    API --> UI
```

| Component | Responsibility |
|---|---|
| `frontend/` | React and Vite user interface, including light and dark themes |
| `backend/` | FastAPI routes, application services, database models, and Alembic migrations |
| Training worker | Executes queued training jobs separately from API request handling |
| `data/` | Sample datasets used by built-in examples |
| `docs/` | User guide, operator guide, model catalogue, CI/CD specification, and release procedure |

## Run locally

Prerequisites: Python, Node.js 22, and `uv`.

```bash
# Install backend dependencies.
scripts/install.sh --backend

# Apply database migrations and start the API.
cd backend
../.venv/bin/python -m alembic upgrade head
../.venv/bin/python -m uvicorn app.main:app --port 8010 --reload
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend defaults to `http://localhost:8010` for the API. For a non-local build, set `VITE_API_BASE` at build time and add the frontend origin to the backend's `CORS_ORIGINS`. Create the initial administrator using the procedure in [`docs/OPERATOR_GUIDE.md`](docs/OPERATOR_GUIDE.md).

## Checks

```bash
# Backend tests (after installing the backend development dependencies).
.venv/bin/python -m pytest backend/tests

# Frontend tests and production build.
cd frontend
npm test
npm run build
```

The current CI workflow runs backend tests, migration checks, and the frontend production build. The repository's CI specification notes that frontend unit tests are not yet part of the workflow; see [`docs/cicd/SPEC.md`](docs/cicd/SPEC.md).

## Deployment status

**The repository documents deployment blockers; the checked-in Compose stack should not be treated as deployable as-is.** The specific issues and proposed fixes are tracked in [`docs/cicd/SPEC.md`](docs/cicd/SPEC.md). Review that document and [`docs/OPERATOR_GUIDE.md`](docs/OPERATOR_GUIDE.md) before attempting a deployment.

## Documentation

- [User guide](docs/USER_GUIDE.md)
- [Operator guide](docs/OPERATOR_GUIDE.md)
- [Model catalogue and capability boundaries](docs/MODEL_TIERS.md)
- [CI/CD specification and known blockers](docs/cicd/SPEC.md)
- [Release and rollback procedure](docs/cicd/RELEASING.md)
- [Contribution guidelines](CONTRIBUTING.md)
- [Security policy](SECURITY.md)

## Project status

This is an actively developed ML workbench. Model availability, supported training configurations, CI coverage, and deployment readiness should be assessed from the linked documentation and current workflow results—not inferred from the product interface alone.

## License

This project is licensed under the **MIT License**. You may use, modify, distribute, and sublicense the project in accordance with the terms in [`LICENSE`](LICENSE).

Third-party dependencies, model weights, datasets, and other bundled assets may be governed by separate licenses. See their respective notices and terms.

## Repository metadata, releases, and deployment

- [GitHub About description and topic tags](.github/REPOSITORY_METADATA.md)
- [Release process](RELEASE.md) · [Changelog](CHANGELOG.md)
- [Deployment guide](DEPLOYMENT.md)
- [CI workflow](.github/workflows/)
- [Dependency update automation](.github/dependabot.yml)
