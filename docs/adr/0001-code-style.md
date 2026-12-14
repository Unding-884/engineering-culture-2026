# ADR 0001: Linter and Formatter Selection (`ruff` + `pre-commit`)

- **Status:** Accepted
- **Date:** `<2026-12-14>`
- **PR:** `https://github.com/Unding-884/engineering-culture-2026/pull/13`

## Context

Style debates during code review slow down pull requests and create inconsistency when contributors run different local tools or configurations. Every developer who clones the repository should have the exact same automated checks.

## Decision

We adopt **Ruff** (`ruff` linter and `ruff format`) as the single tool for linting and formatting, enforced consistently via:
- `make lint` running `ruff format --check` and `ruff check`
- `.pre-commit-config.yaml` in the repository root with `ruff` hooks (linter and formatter) pinned to a specific `rev`
- `pre-commit` included in the `dev` dependencies of `pyproject.toml`
- `.github/CODEOWNERS` defining repository ownership for reviews

## Consequences

### Positive
- Eliminates style discussions in PR reviews; formatting and lint rules are settled automatically.
- Fast execution in both local pre-commit hooks and CI (`make lint`).
- Identical check suite for every contributor out of the box.

### Negative / Trade-offs
- Contributors must install `pre-commit` (or run `make lint`) before pushing.
- Upgrading `ruff` requires updating the pinned `rev` in `.pre-commit-config.yaml` and `pyproject.toml` together.