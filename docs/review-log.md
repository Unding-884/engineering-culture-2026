# PR Review Log

A log of pull request reviews, key findings (Blocker / Suggestion / Nit), and their resolution status.

---

## PR #3 — Pagination for `GET /items`
- **PR:** [LyahovchukSergiy/engineering-culture-2026-template#3](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/3) (commit `bdb3dd1`)
- **Date:** `<2026-12-14>`

### Findings
- **[Blocker]** `src/app/main.py` (line 27): `items[offset:limit]` slices up to index `limit` instead of `items[offset : offset + limit]`, returning `[]` whenever `offset >= limit`.
- **[Suggestion]** `tests/test_pagination.py` (lines 14–26): Assert exact `total` and `len(items)`, add a test with `offset > 0`, and create > 100 items in `test_limit_is_capped` to verify the 100-item cap.
- **[Nit]** `src/app/main.py` (lines 26–28): Remove debug `print(...)` and reuse `len(items)` instead of calling `storage.list_all()` twice.

---

## PR #4 — Update endpoint (`PATCH /items/{item_id}`)
- **PR:** [LyahovchukSergiy/engineering-culture-2026-template#4](https://github.com/LyahovchukSergiy/engineering-culture-2026-template/pull/4) (commit `ed4af59`)
- **Date:** `<2026-12-14>`

### Findings
- **[Blocker]** `src/app/main.py` (lines 55–59): Raise `HTTPException(status_code=404)` when `item is None` instead of silently creating a record, and expose an update method on `storage` instead of mutating `storage._items` directly.
- **[Suggestion]** `src/app/main.py` (line 43) & `tests/test_update.py` (lines 9–17): `created=datetime.now(UTC)` is evaluated once at import time; preserve `item.created_at` on update, and add tests for `404` and preserved fields.
- **[Nit]** `src/app/main.py` (lines 57, 61): Remove debug `print(...)` statements.