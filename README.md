# Campaign Rules Service

Сервис управления статусами рекламных кампаний на основе набора бизнес-правил с приоритетом.

Проект реализован в рамках тестового задания на позицию Python Backend разработчика.


## Технологический стек

- Python 3.11
- FastAPI
- SQLAlchemy 2.0
- Alembic
- PostgreSQL 16
- Pydantic v2
- Pytest
- Docker + Docker Compose


# Описание задачи

Сервис вычисляет `target_status` рекламной кампании на основе набора бизнес-правил.

## Статусы кампании

- `active`
- `paused`

Каждая кампания содержит:

- `current_status` — фактический статус
- `target_status` — вычисленный системой статус


# Логика правил (в порядке приоритета)

Правила выполняются строго сверху вниз. Как только правило срабатывает — дальнейшие проверки не выполняются.


## 1. Кампания не управляется

Если:

    is_managed = false

Тогда:

- Правила не применяются
- `target_status` не изменяется
- Вычисление прекращается


## 2. Проверка расписания

Если:

    schedule_enabled = true

И текущее время вне активных слотов — кампания переводится в `paused`.

Особенности:

- `day_of_week` хранится как `0..6` (понедельник = 0)
- Интервал считается активным при условии:

    start_time <= current_time < end_time

- Время интерпретируется в UTC


## 3. Низкий остаток товара

Если задан `stock_days_min` и:

    stock_days_left < stock_days_min

Кампания переводится в `paused`.


## 4. Превышен дневной бюджет

Если задан `budget_limit` и:

    spend_today >= budget_limit

Кампания переводится в `paused`.


## 5. Иначе

Если ни одно правило не сработало — кампания становится `active`.


# Архитектура проекта

    app/
      main.py
      core/
        config.py
        db.py
      models/
      schemas/
      rules/
      services/
      api/
      tests/
    alembic/
    docker-compose.yml
    docker-compose.test.yml
    Dockerfile
    README.md


## Слои приложения

- models/ — SQLAlchemy модели
- schemas/ — Pydantic схемы
- rules/ — движок правил (расширяемая архитектура)
- services/ — бизнес-логика
- api/ — HTTP-слой (FastAPI)
- tests/ — unit и API тесты


# Запуск проекта (dev режим)

## Сборка и запуск

    docker compose up --build

Сервис будет доступен по адресу:

    http://localhost:8000

Swagger документация:

    http://localhost:8000/docs


## Применение миграций вручную

    docker compose run --rm api alembic upgrade head


# Запуск тестов (изолированная тестовая БД)

Проект использует отдельный compose-файл для тестов.

## Запуск тестов

    docker compose -f docker-compose.yml -f docker-compose.test.yml \
    up --build --abort-on-container-exit --exit-code-from api_test

Ожидаемый результат:

    9 passed

После завершения:

    docker compose -f docker-compose.yml -f docker-compose.test.yml down -v


# API

## Создание кампании

POST /campaigns

Пример:

{
  "name": "Test campaign",
  "is_managed": true,
  "schedule_enabled": false,
  "current_status": "active",
  "target_status": "active",
  "stock_days_left": 10,
  "stock_days_min": 5,
  "spend_today": "0.00",
  "budget_limit": "100.00"
}


## Получить список кампаний

GET /campaigns


## Кампании, требующие синхронизации

GET /campaigns?needs_sync=true

Возвращает кампании, где:

    current_status != target_status


## Добавить слот расписания

POST /campaigns/{id}/schedule

{
  "day_of_week": 0,
  "start_time": "09:00:00",
  "end_time": "18:00:00"
}


## Вычислить статус кампании

POST /campaigns/{id}/evaluate

Ответ:

{
  "target_status": "paused",
  "triggered_rule": "schedule",
  "rule_details": "Current time is outside active schedule slots"
}


## Dry run режим

POST /campaigns/{id}/evaluate?dry_run=true

Поведение:

- target_status не сохраняется
- запись в rule_evaluation_logs не создаётся
- возвращается только результат вычисления


## История вычислений

GET /campaigns/{id}/history


# Тестирование

## Unit-тесты правил

Покрывают:

- приоритет правил
- граничные условия времени
- budget_limit >=
- поведение is_managed=false


## API-тесты

Проверяют:

- создание кампании
- запись истории
- отсутствие записи при dry_run
- работу schedule правила

Тесты используют отдельную тестовую БД и полностью изолированы от dev-окружения.


# Расширяемость

Архитектура правил построена через общий интерфейс:

    class Rule(Protocol):
        def evaluate(...) -> Optional[RuleOutcome]

Чтобы добавить новое правило:

1. Создать класс в rules/
2. Добавить его в build_engine()
3. Не требуется изменять существующий код


# Работа со временем

- Используется datetime.now(timezone.utc)
- Расписание интерпретируется в UTC
- Интервал считается активным при условии:

    start <= now < end


# Миграции

Создать новую миграцию:

    docker compose run --rm api alembic revision --autogenerate -m "message"

Применить:

    docker compose run --rm api alembic upgrade head

Alembic использует DATABASE_URL из переменных окружения.


# Итог

Реализовано:

- корректная приоритетная система правил
- расширяемый rules engine
- логирование вычислений
- режим dry_run
- фильтр needs_sync
- unit и API тесты
- изолированная тестовая база
- Docker-инфраструктура


