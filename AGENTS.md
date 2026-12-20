# AGENTS.md

## Проєкт

Вебсервіс електронної черги на консультацію на Python 3.12 та FastAPI (`src/app/` — основний код і роути, `legacy/` — легасі-модуль із зафіксованими тестами, `tests/` — автотести на `pytest`, `docs/` — документація та ADR).

## Команди

- `make install` — створити `.venv` і встановити залежності
- `make lint` — перевірити форматування (`ruff format --check`) і правила лінтера (`ruff check .`)
- `make test` — прогнати всі тести (`pytest`)
- `make run` — підняти сервіс локально (`APP_RELOAD=1`)
- `make build` — зібрати Docker-образ
- `make clean` — видалити `.venv` та кеші

Перед кожним комітом обов’язково запускати `make lint && make test`.

## Правила

- **Захист гілок:** у `main` зміни потрапляють лише через Pull Request із пройденими обов’язковими перевірками `lint` та `test`.
- **Формат комітів:** Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`, `ci:`, `chore:`).
- **Тести:** Never disable, skip, or weaken existing tests—if a test fails, fix the code, not the test.
- **Секрети та CI:** Never touch `.env`, secrets, or `.github/workflows` without a separate PR.

## Як працювати

- Спочатку коротко спланувати зміни (які файли і навіщо), потім редагувати код.
- Тримати diff невеликим і сфокусованим на одній задачі (один PR — одна логічна зміна).
- Якщо вимоги неоднозначні або бракує контексту — запитати, а не вгадувати.
