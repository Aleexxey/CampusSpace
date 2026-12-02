# CampusSpace — Система бронирования учебных пространств

Веб-сервис для поиска, фильтрации и бронирования университетских аудиторий, коворкингов, переговорных и компьютерных классов (Кейс №2, роль **Разработчик**).

## Соответствие требованиям задания
1. **Архитектура БД (12 сущностей)**: `roles`, `users`, `buildings`, `room_types`, `rooms`, `amenities`, `room_amenities`, `recurring_rules`, `bookings`, `booking_status_logs`, `reviews`, `notifications` — визуализирована в `docs/ER_DIAGRAM.md` (Mermaid ER-диаграмма, легко импортируется в draw.io).
2. **Многоролевая модель доступа (3 роли)**:
   - **Студент** (`Соколов Артём Максимович`, `Крылова Валерия Андреевна`) — поиск, бронь коворкингов/переговорных (авто-подтверждение), отправка заявок на спец-классы, отзывы, личный кабинет.
   - **Преподаватель** (`Лебедева Елена Викторовна`) — бронирование лекционных и учебных аудиторий, регулярные слоты.
   - **Администратор кампуса** (`Морозов Дмитрий Сергеевич`) — отдельная вкладка модерации заявок (`pending` → `confirmed` / `rejected`).
3. **Поиск и фильтрация по 5 параметрам**: ключевое слово + корпус (включая клик по интерактивной схеме кампуса), тип помещения, оснащение, минимальная вместимость, режим одобрения.
4. **Ключевой сценарий (End-to-End)**: Интерактивная карта кампуса / каталог → Фильтрация → Календарь слотов на выбранную дату → Создание бронирования → Автоматический переход в Личный кабинет с активной заявкой, журналом статусов и уведомлением.
5. **API и документация Swagger**: интерактивный OpenAPI доступен по адресу `http://127.0.0.1:8000/docs`.
6. **Адаптивная вёрстка**: Tailwind CSS (десктопная сетка и мобильная адаптация).

## Быстрый запуск локально

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload
```

После запуска откройте:
- Веб-приложение: `http://127.0.0.1:8000`
- Документация Swagger API: `http://127.0.0.1:8000/docs`

## Рекомендуемая история коммитов для GitHub (требование о поэтапной разработке)
Чтобы в истории репозитория корректно отображался пошаговый прогресс выполнения работы с вашего аккаунта, делайте коммиты последовательно по этапам:
1. `git commit -m "chore: init project structure and dependencies"` (`requirements.txt`, `README.md`)
2. `git commit -m "docs: add ER diagram with 12 database entities"` (`docs/ER_DIAGRAM.md`)
3. `git commit -m "feat(db): implement SQLAlchemy models and database connection"` (`app/database.py`, `app/models.py`)
4. `git commit -m "feat(seed): add realistic university rooms, users and schedule seed data"` (`app/seed.py`)
5. `git commit -m "feat(api): implement FastAPI endpoints for rooms, slots, bookings and reviews"` (`app/schemas.py`, `app/main.py`)
6. `git commit -m "feat(ui): build responsive frontend with campus map, slot calendar and personal cabinet"` (`static/index.html`)
