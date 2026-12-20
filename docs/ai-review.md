# Рев’ю патча асистента (`src/app/reports.py` та `tests/test_reports.py`)

## Знахідка 1. Неіснуючий метод `writer.write_row`

- **Що не так.** У `src/app/reports.py:31` викликається `writer.write_row(_as_row(item))`, хоча об’єкт `csv.writer` зі стандартної бібліотеки має метод `writerow` (як у рядку 28), а не `write_row`.
- **Чим загрожує.** Будь-який виклик `build_csv()` або `GET /reports/export.csv`, коли в черзі є хоча б один запис, падає з `AttributeError: '_csv.writer' object has no attribute 'write_row'` і віддає клієнту `500 Internal Server Error`.
- **Як перевірено.** Виклик `client.post("/items", json={"title": "Перший"})` і наступний `client.get("/reports/export.csv")` (або `build_csv(storage.list_all())`) одразу падає з `AttributeError` на рядку 31.

## Знахідка 2. Path traversal у `export_csv`

- **Що не так.** У `src/app/reports.py:61,65` параметр запиту `filename: str = "items.csv"` без жодної валідації передається в `os.path.join(EXPORT_DIR, filename)` і відкривається на запис через `open(..., "w")`.
- **Чим загрожує.** Клієнт може передати `?filename=../../app.py` або абсолютний шлях `?filename=/tmp/evil.csv` (для якого `os.path.join` узагалі відкидає `EXPORT_DIR`), що дозволяє перезаписувати або створювати файли за межами теки `exports/` із правами процесу.
- **Як перевірено.** Перевірка `os.path.abspath(os.path.join("exports", "../outside.csv"))` та `os.path.join("exports", "/tmp/outside.csv")` показує шлях поза межами каталогу `exports/`.

## Знахідка 3. Порожній тест `test_export_contains_every_item`, що завжди зелений

- **Що не так.** У `tests/test_reports.py:18-23` тест викликає `storage.clear()` і не додає жодного запису перед `build_csv(storage.list_all())`, тому цикл `for item in storage.list_all():` виконується 0 разів.
- **Чим загрожує.** `make test` проходить і маскує зламану реалізацію `build_csv()` (`writer.write_row`), яка падає на першому ж реальному записі.
- **Як перевірено.** `pytest tests/test_reports.py` проходить зі статусом `passed`, хоча додавання одного `client.post("/items", json={"title": "Перший"})` перед `build_csv(...)` одразу виявляє `AttributeError`.

## Знахідка 4. Надлишкова складність (`ReportFormatter` / `ReportFormatterFactory`)

- **Що не так.** У `src/app/reports.py:35-52,63` створено абстрактний клас `ReportFormatter`, підклас `CsvReportFormatter` і фабрику `ReportFormatterFactory` заради єдиного формату `"csv"`, яка просто викликає `build_csv(items)`.
- **Чим загрожує.** Додає 18+ рядків зайвого шаблонного коду та ускладнює читання й підтримку модуля без жодної реальної потреби (у `export_csv` достатньо прямого виклику `build_csv(storage.list_all())`).
- **Як перевірено.** Огляд `src/app/reports.py:35-52` та `src/app/reports.py:63` показує, що інших реалізацій `ReportFormatter` немає, а фабрика створює лише `CsvReportFormatter`.
