# Runbook: Черга на консультацію

## Як запустити

У контейнері (останній реліз `v0.1.1`, `APP_ENV` обов’язкова):

```bash
docker run -d --name starter-service -p 8000:8000 -e APP_ENV=production ghcr.io/unding-884/engineering-culture-2026:v0.1.1
```

Локально (у `.env` має бути `APP_ENV=local`):

```bash
make run
```

## Як перевірити, що сервіс живий

```bash
curl -fsS http://127.0.0.1:8000/health
```

Очікувана відповідь (`200 OK`):

```json
{"status":"ok","version":"0.1.1"}
```

Перевірка метрик (`requests_total`, `errors_total`, `duration_ms_p95`):

```bash
curl -fsS http://127.0.0.1:8000/metrics
```

## Де логи

У контейнері (однорядкові JSON-логи пишуться в `stdout`):

```bash
docker logs -f starter-service
```

Якщо ім’я контейнера інше:

```bash
docker ps
docker logs -f <container_id>
```

При локальному запуску (`make run`) логи виводяться безпосередньо в термінал процесу.

## Як відкотити реліз

Детальний приклад інциденту: [docs/rollback.md](rollback.md).

Команда для негайного відкату на стабільний `v0.1.0`:

```bash
docker run --rm -p 8000:8000 ghcr.io/unding-884/engineering-culture-2026:v0.1.0
```

Якщо поточний контейнер запущено у фоні:

```bash
docker rm -f starter-service
docker run -d --name starter-service -p 8000:8000 ghcr.io/unding-884/engineering-culture-2026:v0.1.0
```

## Сплеск помилок 500

1. Перевірити `errors_total` у метриках та знайти причину (`error`, `path`, `ts`) у JSON-логах:

```bash
curl -fsS http://127.0.0.1:8000/metrics
grep '"status": 500' service.log | head -5
```

2. Якщо збій триває після останнього релізу — негайно відкотити контейнер на попередній стабільний тег `v0.1.0` (або відкотити проблемний PR на `main`):

```bash
docker rm -f starter-service && docker run -d --name starter-service -p 8000:8000 ghcr.io/unding-884/engineering-culture-2026:v0.1.0
```
