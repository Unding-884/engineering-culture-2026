# Onboarding за README

## Звіт, який написав я

- **Репозиторій, який протестувала:** [LyahovchukSergiy/sensor-log](https://github.com/LyahovchukSergiy/sensor-log)
- **Issue зі звітом:** [LyahovchukSergiy/sensor-log#24](https://github.com/LyahovchukSergiy/sensor-log/issues/24)
- **Скільки часу зайняло:** ~15 хв 30 с

Коротко: під час проходження інструкції з чистого клону виявила 4 перешкоди (`npm ci` падає через відсутній `package-lock.json`, `docker build` падає на `COPY config.json` до кроку 3, контейнер вимагає не задокументований `SENSOR_LOG_TOKEN`, а порт усередині контейнера `4000` замість `8080`). Після виправлення порядку кроків, передачі токена й `-p 8080:4000` перевірила `/healthz` і зафіксувала всі пропозиції в issue.

## Зауваження про мій README

- **Issue у моєму репозиторії:** зовнішній `Onboarding за README: звіт` не створювався.
