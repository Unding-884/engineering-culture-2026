# Безпека сервісу

## Модель загроз

### Над чим ми працюємо

The service is a FastAPI-based HTTP API for managing an electronic consultation queue for students meeting with an instructor or mentor. The clients are students and instructors or mentors.

The data flow is straightforward: HTTP requests arrive at `uvicorn` on port `8000` via `GET /health`, `GET /items`, `POST /items`, `GET /items/{item_id}`, and `DELETE /items/{item_id}`. Input payloads are validated by the Pydantic `ItemCreate` model, then stored in `ItemStorage._items` in process memory and lost when the container restarts. There is currently no authentication, authorization, or role separation.

Both the repository and the public GHCR container image  are publicly accessible, so the source code, routes, and data models are public. Configuration is passed via environment variables, and the container process runs as the non-root `app` user. The most valuable assets are queue availability during consultation hours, integrity of queue entries, and keeping secrets and vulnerable dependencies out of the repository and image.

### Що може піти не так: три найімовірніші шляхи

1. **Spoofing / Elevation of Privilege (missing authentication and authorization):** Anyone with network access to the service can call `DELETE /items/{item_id}` or list/filter all entries via `GET /items`, acting as an instructor or another student.
2. **Denial of Service (unbounded in-memory storage and `description` field):** `POST /items` does not limit either the total number of items in `ItemStorage._items` or the length of `description`, so repeated or oversized requests can exhaust process memory and crash the container (OOM).
3. **Information Disclosure / Supply Chain (secret leakage or vulnerable dependencies in the public image):** Accidental commits or packaging of secrets (such as `.env`) or outdated dependencies with known CVEs in `requirements.txt` or the `python:3.12-slim` base image.

### Що ми з цим зробимо

1. **Missing authentication and authorization — backlog:** For local coursework runs this is acceptable for now, and before any shared network deployment we will add token-based authentication (with separate student/instructor roles) and replace in-memory storage with a persistent database.
2. **Denial of Service via memory and `description` — fix next / backlog:** Add a `max_length` constraint on `description` in `ItemCreate` and a simple queue capacity limit (or reverse-proxy rate limiting) as a lightweight safeguard without changing the architecture.
3. **Secret leakage and vulnerable dependencies — mitigated now:** `.env` is excluded via `.gitignore` and omitted from `Dockerfile` (`COPY requirements.txt` and `COPY src/` without `COPY . .`), the container runs as non-root user `app`, and runtime dependencies are pinned in `requirements.txt` for regular auditing.

### Чи достатньо добре

We verify these controls through CI and container checks: `make test` and `make lint` in CI (`lint`, `test`) verify API behavior and input validation (`422` on invalid `POST /items`), `make build` and `Dockerfile` ensure the image runs as non-root `app` without `.env` inside, and `docker run` checks confirm `APP_ENV` is enforced at startup. We also periodically review dependency audit alerts for `requirements.txt`.

We will revisit this threat model whenever the data model changes, a persistent database or authentication is added, or the service is deployed outside a local environment.
