# Черга на консультацію

[![CI](https://github.com/Unding-884/engineering-culture-2026/actions/workflows/ci.yml/badge.svg)](https://github.com/Unding-884/engineering-culture-2026/actions/workflows/ci.yml)

## Призначення

Вебсервіс для організації електронної черги студентів на консультацію до викладача або ментора. Студенти можуть додавати записи до черги та перевіряти їхній статус, а викладачі чи ментори — переглядати поточний список, фільтрувати його за статусом і назвою, видаляти оброблені записи та формувати службове текстове зведення через `/summary`. Проєкт побудовано на FastAPI і створено для прозорого обліку звернень без живих черг під кабінетом.

## Вимоги

Для локального запуску та тестування потрібні:
- **Python 3.12** або новіший
- **`make`**
- **`git`** і **`curl`**
- **Docker** (для збірки образу `make build` або запуску релізу з GHCR)

Альтернативно можна працювати у браузері через GitHub Codespaces (**Code → Codespaces → Create codespace on main**), де середовище вже налаштоване.

## Запуск

### Локально з вихідного коду

1. Клонуйте репозиторій, перейдіть у папку проєкту та створіть локальний `.env` з обов’язковим `APP_ENV=local`:

```bash
git clone https://github.com/Unding-884/engineering-culture-2026.git
cd engineering-culture-2026
cp .env.example .env
printf '\nAPP_ENV=local\n' >> .env
```

2. Запустіть сервіс (перший запуск автоматично створить `.venv` і встановить залежності):

```bash
make run
```

### З релізного Docker-образу

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/unding-884/engineering-culture-2026:v0.1.1
```

### Перевірка роботи (`/health`)

У другому терміналі перевірте, що сервіс відповідає:

```bash
curl http://127.0.0.1:8000/health
```

Очікувана відповідь (`200 OK`):

```json
{"status":"ok","version":"0.1.1"}
```

Основні ендпойнти:
- `GET /health` — перевірка живості сервісу
- `GET /items` — список записів у черзі (підтримує фільтри `status` і `q`)
- `POST /items` — додати новий запис у чергу
- `GET /items/{item_id}` — деталі запису за ідентифікатором
- `DELETE /items/{item_id}` — видалити запис за ідентифікатором
- `GET /summary` — службове текстове зведення (вимагає заголовок `X-Internal-Key`)

## Конфігурація

Налаштування зчитуються зі змінних оточення (локально — з файлу `.env`, який додано до `.gitignore` і не потрапляє в Git або Docker-образ). Перелік ключів наведений у `.env.example`:

| Змінна | Призначення | За замовчуванням |
| --- | --- | --- |
| `APP_NAME` | Назва сервісу в API та логах | `Starter Service` |
| `APP_ENV` | Середовище виконання (`local`, `production` тощо); **обов’язкова** для старту сервера | Немає (обов’язкова) |
| `APP_HOST` | Хост, на якому запускається сервер (`0.0.0.0` у Docker) | `127.0.0.1` |
| `APP_PORT` | Порт HTTP-сервера | `8000` |
| `APP_LOG_LEVEL` | Рівень логування | `info` |
| `APP_RELOAD` | Автоматичний перезапуск при зміні коду (`1`/`true`/`yes`) | `0` |
| `INTERNAL_API_KEY` | Ключ доступу до службового ендпойнта `/summary` через `X-Internal-Key` | Порожній рядок (`/summary` віддає `503`) |

## Тести

Щоб прогнати всі тести та перевірити стиль коду:

```bash
make test
make lint
```

Очікуваний результат `make test` — усі тести у `tests/` (включно з `tests/legacy/`) проходять зі статусом `passed` (код виходу `0`).

Допоміжні команди `Makefile`:
- `make install` — створити `.venv` і встановити залежності
- `make build` — зібрати Docker-образ
- `make clean` — видалити `.venv` та кеші

## Документація

- **Портал документації (GitHub Pages):** https://unding-884.github.io/engineering-culture-2026/
- [docs/ci.md](docs/ci.md) — розбір дефектів і виправлень CI-пайплайна
- [docs/review-log.md](docs/review-log.md) — журнал код-рев’ю PR
- [docs/rollback.md](docs/rollback.md) — звіт про відкат релізу `v0.1.1 → v0.1.0`
- [docs/security.md](docs/security.md) — модель загроз, інциденти безпеки та OWASP-знахідка
- [docs/adr/0001-code-style.md](docs/adr/0001-code-style.md) — ADR щодо лінтера й форматера (`ruff`)
- [docs/adr/0002-pricing-refactoring.md](docs/adr/0002-pricing-refactoring.md) — ADR щодо рефакторингу `legacy/pricing.py`
- [SECURITY.md](SECURITY.md) — політика повідомлення про вразливості
- [CHANGELOG.md](CHANGELOG.md) — історія змін релізів
