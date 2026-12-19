# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.1] - 2026-12-16

### Changed
- **Breaking:** `APP_ENV` no longer has a default value (`local` was removed). The service now requires `APP_ENV` to be explicitly set at startup (for example, `APP_ENV=local` in `.env` or `-e APP_ENV=prod` in Docker) and raises a `RuntimeError` if it is missing.

## [0.1.0] - 2026-12-16

### Added
- FastAPI consultation queue HTTP API (`GET /health`, `GET /items` with `status` and `q` filtering, `POST /items`, `GET /items/{item_id}`, and `DELETE /items/{item_id}`).
- Environment-based configuration via `APP_*` variables (with `.env` support for local runs).
- Production Docker image (`Dockerfile` + pinned `requirements.txt`) running as a non-root user on port `8000`.
- Automated CI checks and tag-based GitHub Container Registry (`ghcr.io`) image + GitHub Release publishing.

[Unreleased]: https://github.com/Unding-884/engineering-culture-2026/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/Unding-884/engineering-culture-2026/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/Unding-884/engineering-culture-2026/releases/tag/v0.1.0
