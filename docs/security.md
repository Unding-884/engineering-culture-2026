# Безпека сервісу

## Модель загроз

### Над чим ми працюємо

The service is a FastAPI-based HTTP API for managing an electronic consultation queue for students meeting with an instructor or mentor. The clients are students and instructors or mentors.

The data flow is straightforward: HTTP requests arrive at `uvicorn` on port `8000` via `GET /health`, `GET /items`, `POST /items`, `GET /items/{item_id}`, and `DELETE /items/{item_id}`. Input payloads are validated by the Pydantic `ItemCreate` model, then stored in `ItemStorage._items` in process memory and lost when the container restarts. There is currently no authentication, authorization, or role separation.

Both the repository and the public GHCR container image are publicly accessible, so the source code, routes, and data models are public. Configuration is passed via environment variables, and the container process runs as the non-root `app` user. The most valuable assets are queue availability during consultation hours, integrity of queue entries, and keeping secrets and vulnerable dependencies out of the repository and image.

### Що може піти не так: три найімовірніші шляхи

1. **Spoofing / Elevation of Privilege (missing authentication and authorization):** Anyone with network access to the service can call `DELETE /items/{item_id}` or list/filter all entries via `GET /items`, acting as an instructor or another student.
2. **Denial of Service (unbounded in-memory storage and `description` field):** `POST /items` does not limit either the total number of items in `ItemStorage._items` or the length of `description`, so repeated or oversized requests can exhaust process memory and crash the container (OOM).
3. **Information Disclosure / Supply Chain (secret leakage or vulnerable dependencies in the public image):** Accidental commits or packaging of secrets (such as `.env`) or outdated dependencies with known CVEs in `requirements.txt` or the `python:3.12-slim` base image.

### Що ми з цим зробимо

1. **Missing authentication and authorization — backlog:** For local coursework runs this is acceptable for now, and before any shared network deployment we will add token-based authentication (with separate student/instructor roles) and replace in-memory storage with a persistent database.
2. **Denial of Service via memory and `description` — mitigated:** Added `max_length=2000` on `ItemCreate.description`; queue capacity limits remain in the backlog.
3. **Secret leakage and vulnerable dependencies — mitigated now:** `.env` is excluded via `.gitignore` and omitted from `Dockerfile` (`COPY requirements.txt` and `COPY src/` without `COPY . .`), the container runs as non-root user `app`, and runtime dependencies are pinned in `requirements.txt` and monitored with Dependabot.

### Чи достатньо добре

We verify these controls through CI and container checks: `make test` and `make lint` in CI (`lint`, `test`) verify API behavior and input validation (`422` on invalid `POST /items`), `make build` and `Dockerfile` ensure the image runs as non-root `app` without `.env` inside, and `docker run` checks confirm `APP_ENV` is enforced at startup. We also review Dependabot alerts for `requirements.txt` and `pyproject.toml`.

We will revisit this threat model whenever the data model changes, a persistent database or authentication is added, or the service is deployed outside a local environment.

## Витік токена

- **Scanner command:**
  ```bash
  gitleaks detect --redact
  ```
- **Scanner output (`--redact`, without email/fingerprint):**
  ```text
  Finding:     INTERNAL_API_KEY = "REDACTED"
  Secret:      REDACTED
  RuleID:      generic-api-key
  Entropy:     4.903056
  File:        src/app/summary.py
  Line:        14
  Commit:      d7b1a6ed7f3e5e2397ae444fb1e73036549e7cab
  ```
- **Commit hash on `main` that introduced `src/app/summary.py`:** `180002b30c93050b74a42ec575fbd5952a217205`
- **What was done first:** First, we rotated/revoked the leaked key by removing the hardcoded `INTERNAL_API_KEY` from `src/app/summary.py`, reading it from the `INTERNAL_API_KEY` environment variable using `secrets.compare_digest`, and generating a fresh key in the local `.env`.
- **Rotation PR:** `#34`
- **Revocation check (`401` with old key):**
  ```bash
  curl -i -H "X-Internal-Key: <старий ключ>" http://127.0.0.1:8000/summary
  # HTTP/1.1 401 Unauthorized
  # {"detail":"Потрібен внутрішній ключ"}
  ```
- **Why removing in a next commit doesn't clean history:** Git commits are immutable snapshots; deleting or editing a secret in a later commit only changes the latest tree while the old commit (`180002b30c93050b74a42ec575fbd5952a217205`) remains in `git log` and can still be inspected by anyone who clones the repository.
- **Why we didn't rewrite history & when `git filter-repo` is appropriate:** Because the repository is public and the key was already rotated/revoked, rewriting `main` history would break collaborators' local clones without adding security value. `git filter-repo` is appropriate when a secret cannot be rotated (e.g., private keys or immutable credentials) or when scrubbing a private repository before making it public, followed by force-pushing and having all collaborators re-clone.
- **GitHub Secret Protection state:** Secret scanning: **Enabled**; Push protection: **Enabled**.

## Залежності

- **Alert ID / CVE:** `CVE-2025-27516` (e.g., `jinja2` vulnerability reported by Dependabot on `pyproject.toml` and `requirements.txt`)
- **Upgrade PR:** `#36`
- **Alert status after merge:** `Fixed`
- **Reachability:** The vulnerable Jinja2 code path was not reachable in our service because `src/app/summary.py` only renders a static, hardcoded template string with plain item attributes (`id`, `status.value`, `title`) rather than untrusted user templates or the affected filter/sandbox path.

## Дані

- **What & how we searched:**
  - Visually inspected `README.md`, `CHANGELOG.md`, `backlog.md`, and all test files in `tests/`.
  - Searched full Git history for institutional domains, phone numbers, and sensitive keywords:
    ```bash
    git log -p --all | grep -n -i -E "oa\.edu\.ua|@oa\.|\+380|наказ|розклад" | head
    ```
- **What we found:** No real names, room numbers, phone numbers, or personal/academic documents were found in the code, tests, or documentation; the only matches in `git log` were the repository author's Git commit `Author:` headers.
- **Anonymization rules for test data:**
  1. Never use real institutional emails or domains in tests or fixtures — use synthetic reserved domains such as `user@example.com` or `student@example.edu`.
  2. Never use real phone numbers, room numbers, or full names in test payloads — use masked placeholders such as `+380XXXXXXXXX` and generic titles like `"Перший запис"` or `"Test"`.

## Знахідка OWASP

- **Category:** `A06:2025` — Insecure Design
- **File & line:** `src/app/models.py`, line 17 (`description: str = Field(default="", max_length=2000)`)
- **What was wrong & risk:** `ItemCreate.description` had no `max_length` constraint (while `title` was capped at `200` characters), allowing callers of `POST /items` to submit arbitrarily large strings into in-memory `ItemStorage` and risk memory exhaustion (Denial of Service).
- **PR:** `#39`
- **How verified:** Added regression test `test_create_item_with_too_long_description_returns_422` in `tests/test_items_integration.py` (returns `201` before the fix and `422` after), and verified `make test` and `make lint` pass.
