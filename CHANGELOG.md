# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-16

### Added
- FastAPI consultation queue HTTP API (`GET /health`, `GET /items` with `status` and `q` filtering, `POST /items`, `GET /items/{item_id}`, and `DELETE /items/{item_id}`).
- Environment-based configuration via `APP_*` variables (with `.env` support for local runs).
- Production Docker image (`Dockerfile` + pinned `requirements.txt`) running as a non-root user on port `8000`.
- Automated CI checks and tag-based GitHub Container Registry (`ghcr.io`) image + GitHub Release publishing.

[Unreleased]: https://github.com/Unding-884/engineering-culture-2026/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/Unding-884/engineering-culture-2026/releases/tag/v0.1.0
