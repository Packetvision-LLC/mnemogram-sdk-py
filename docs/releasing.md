# Releasing `mnemogram`

This repository uses a conservative, manual promotion path so package publishing never happens implicitly from a branch push.

## Safe release path

1. Land changes on `main` only after review and green validation.
2. Bump `project.version` in `pyproject.toml` in the change set that is meant to ship.
3. Create and push an annotated tag for that exact version:
   ```bash
   git checkout main
   git pull --ff-only origin main
   git tag -a vX.Y.Z -m "mnemogram vX.Y.Z"
   git push origin vX.Y.Z
   ```
4. In GitHub Actions, run **Release package** manually.
5. Provide the version number and publish first to `testpypi`.
6. Smoke-test the TestPyPI artifact in a clean virtual environment.
7. Re-run the same workflow for `pypi` only after the TestPyPI package is validated.

## Why this is safe

- **No automatic publish on push**: branch pushes and PR merges do not upload packages.
- **Tagged source only**: the workflow checks out `refs/tags/v<version>` so the published artifact always maps to an immutable git tag.
- **Version verification**: the workflow fails if the requested version does not match `pyproject.toml`.
- **Validation before publish**: tests, build, and `twine check` must pass before any upload step runs.
- **Environment gating**: use protected `testpypi` and `pypi` environments in GitHub to require explicit maintainer approval before publishing.

## Required GitHub setup

Configure GitHub environments before using the workflow:

- `testpypi`
- `pypi`

Recommended settings for both environments:

- require reviewer approval before deployment
- use PyPI trusted publishing for each environment
- restrict who can trigger production publishes

## Promotion policy

- Publish every new version to **TestPyPI first**.
- Promote the same tag to **PyPI** only after installation and a basic smoke test succeed.
- If validation fails, fix the issue in a new commit, cut a new version, and repeat the process. Never retag or republish a broken version.
