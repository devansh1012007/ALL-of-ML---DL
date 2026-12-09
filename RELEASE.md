# Release and deployment entry point

The canonical procedures already live in:

- [Release, migrations, and rollback](docs/cicd/RELEASING.md)
- [CI/CD status, blockers, and operating decisions](docs/cicd/SPEC.md)
- [Operator guide](docs/OPERATOR_GUIDE.md)

The existing `.github/workflows/release.yml` validates the tagged commit, publishes the backend image to GHCR, and attaches a frontend archive to a GitHub Release.

The existing `.github/workflows/deploy.yml` is manual and SSH-based. It requires configured staging/production GitHub Environments, environment variables, a pinned known-hosts value, a deployment SSH key, and production approval. Do not dispatch it until the prerequisites in the linked documentation are complete.
