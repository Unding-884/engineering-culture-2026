# AI Log: Фільтрація черги консультацій за статусом

## Exact task and literal prompt

> Фільтрувати чергу консультацій за статусом
>
> Зараз GET /items повертає всю чергу на консультацію разом — і студентів, які ще очікують, і вже проведені консультації. Коли в черзі накопичується понад двадцять записів, переглядати лише активні або лише завершені консультації стає незручно.
> Фільтр за статусом дозволить викладачу або студенту швидко побачити лише потрібну частину черги без зайвого ручного перегляду.
>
> Критерії приймання:
>
>     GET /items?status=done віддає лише записи на консультацію з цим статусом
>     невідоме значення статусу повертає 422 з поясненням, а не порожній список
>     без параметра status відповідь не змінюється
>     є тест на кожен із цих трьох випадків
>
> Поза межами: сортування і пагінація, це окремі фічі.
>
> Pick the smallest remaining feature from backlog.md or your issues, create a branch from main, and build it with your AI assistant. The thing I sent is what you are building.

## What the assistant produced

- Checked `src/app/main.py` and confirmed `GET /items` already had `status: ItemStatus | None = None` implemented and `tests/test_items.py` already had `test_items_filter_by_invalid_status_returns_422` (`422` on unknown status).
- Added the two missing standalone tests in `tests/test_items.py` (`test_items_filter_by_status_returns_only_matching_items` for `GET /items?status=done` and `test_items_without_status_returns_all_items` for `GET /items` without `status`) so each of the 3 acceptance criteria has its own dedicated test.
- Created `docs/ai-log/2026-12-20-status-filter.md`.

## What I fixed manually

- Created a dedicated branch from `main` before committing (since the workspace was on `main`).
- Ran `make lint && make test` locally to verify all tests and formatting checks pass before opening the PR.

## Concrete mistakes

The AI assistant didn't make any mistakes on this small feature, because it had the context of the whole repository and all the tasks done previously.

However, a convincing-looking mistake from Step 4's assistant patch (`src/app/reports.py` and `tests/test_reports.py`) illustrates why generated code and tests must still be verified carefully:

- **Hallucinated `writer.write_row()` masked by an empty loop test:** In `src/app/reports.py:31`, the patch called `writer.write_row(_as_row(item))` with a confident-sounding comment (`# write_row приймає список значень і екранує їх сам.`), even though Python's `csv.writer` only has `writerow()` (used on line 28). At the same time, `tests/test_reports.py:18-23` (`test_export_contains_every_item`) called `storage.clear()` and never inserted any items, so both the loop inside `build_csv()` and the assertion loop in the test executed 0 times. As a result, `make lint` and `make test` both passed in CI while `GET /reports/export.csv` crashed with `AttributeError` (`500`) on any non-empty queue.