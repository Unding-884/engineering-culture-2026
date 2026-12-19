# CI Pipeline Defects and Fixes

This document records the three defects found in `.github/workflows/ci.yml`, how each one was observed in GitHub Actions, and how it was resolved.

---

## 1. Missing `actions/checkout` in the `lint` job

- **What was wrong:** The `lint` job in `.github/workflows/ci.yml` configured `actions/setup-python@v7` (with `cache: pip`) and ran `make lint` without checking out the repository first. Because the runner's workspace was empty, `pyproject.toml` and `Makefile` were not present when the job started.
- **How it was spotted:** In GitHub Actions, the `lint` job failed before starting actual lint work because the repository files could not be found on the runner.
- **How it was fixed:** Added the checkout step (`uses: actions/checkout@v7`) as the first step of the `lint` job in `.github/workflows/ci.yml` (commit `b0526b0a9097261ce94847fc5f1ed467cb504fc2`).

---

## 2. Missing `pull_request` trigger

- **What was wrong:** The `on:` block in `.github/workflows/ci.yml` only listed `push` on `branches: [main]`. Pushing commits to a feature branch or opening a pull request did not trigger any `CI` workflow jobs.
- **How it was spotted:** After pushing to the feature branch and opening a pull request, no `CI` workflow run (`lint`, `test`, `build`) triggered for the `pull_request` event in the Actions tab or PR checks.
- **How it was fixed:** Added `pull_request:` under `on:` in `.github/workflows/ci.yml` alongside `push: branches: [main]` (commit `b0526b0a9097261ce94847fc5f1ed467cb504fc2`).

---

## 3. `continue-on-error: true` masking test failures

- **What was wrong:** The `Тести` step inside the `test` job had `continue-on-error: true`, which caused GitHub Actions to ignore non-zero exit codes from `make test` and report the `test` job as passing even when tests failed.
- **How it was spotted:** When a test was broken, `make test` failed in `build`, while the `test` job still appeared green (`success`) in the `CI` workflow run.
- **How it was fixed:** Removed `continue-on-error: true` from the `Тести` step in `.github/workflows/ci.yml` (commit `b0526b0a9097261ce94847fc5f1ed467cb504fc2`), and verified that breaking a test makes the `test` job turn red before reverting the broken test.
