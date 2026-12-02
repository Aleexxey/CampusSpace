# Архитектура базы данных «CampusSpace» (11 сущностей)

Ниже представлена ER-диаграмма реляционной базы данных. Вы можете вставить этот код в **Mermaid Live Editor** (https://mermaid.live) или в **draw.io** (Arrange → Insert → Advanced → Mermaid) для экспорта в PNG/SVG.

```mermaid
erDiagram
    ROLES ||--o{ USERS : "имеет роль"
    BUILDINGS ||--o{ ROOMS : "включает"
    ROOM_TYPES ||--o{ ROOMS : "классифицирует"
    ROOMS ||--o{ ROOM_AMENITIES : "оснащена"
    AMENITIES ||--o{ ROOM_AMENITIES : "входит в"
    USERS ||--o{ BOOKINGS : "создаёт"
    ROOMS ||--o{ BOOKINGS : "бронируется"
    BOOKINGS ||--o{ BOOKING_STATUS_LOGS : "история статусов"
    USERS ||--o{ BOOKING_STATUS_LOGS : "изменил статус"
    USERS ||--o{ RECURRING_RULES : "настраивает"
    ROOMS ||--o{ RECURRING_RULES : "регулярная бронь"
    RECURRING_RULES ||--o{ BOOKINGS : "порождает"
    USERS ||--o{ REVIEWS : "оставляет"
    ROOMS ||--o{ REVIEWS : "оценивается"
    USERS ||--o{ NOTIFICATIONS : "получает"

    ROLES {
        int id PK
        string code UK "student, teacher, admin"
        string name "Название роли"
    }

    USERS {
        int id PK
        int role_id FK
        string full_name "ФИО пользователя"
        string email UK "Университетская почта"
        string group_or_dept "Группа или кафедра"
        string avatar_initials "Инициалы"
        boolean notify_email "Уведомления на почту"
        boolean notify_push "Внутренние уведомления"
    }

    BUILDINGS {
        int id PK
        string code UK "ИРИТ-РТФ, ГУК, УГИ"
        string name "Полное название корпуса"
        string address "Адрес"
        float map_x "Координата X на схеме кампуса"
        float map_y "Координата Y на схеме кампуса"
    }

    ROOM_TYPES {
        int id PK
        string code UK "coworking, meeting, computer_lab, lecture"
        string name "Тип пространства"
        boolean requires_approval "Требует одобрения админа"
    }

    ROOMS {
        int id PK
        int building_id FK
        int type_id FK
        string room_number "Номер аудитории (Р-314)"
        string title "Название (Коворкинг ИРИТ)"
        int floor "Этаж"
        int capacity "Вместимость (чел.)"
        string access_policy "Правила доступа"
        string image_url "Фотография помещения"
        float avg_rating "Средний рейтинг"
    }

    AMENITIES {
        int id PK
        string code UK "projector, whiteboard, pc, vc_system, sockets"
        string name "Название оборудования"
    }

    ROOM_AMENITIES {
        int room_id PK, FK
        int amenity_id PK, FK
        int quantity "Количество единиц"
    }

    RECURRING_RULES {
        int id PK
        int user_id FK
        int room_id FK
        int weekday "День недели (0-6)"
        string start_time "Время начала (10:00)"
        string end_time "Время окончания (11:30)"
        date valid_until "Действует до"
        boolean is_active "Активно ли правило"
    }

    BOOKINGS {
        int id PK
        int user_id FK
        int room_id FK
        int recurring_rule_id FK "Nullable"
        date booking_date "Дата бронирования"
        string start_time "Начало слота"
        string end_time "Конец слота"
        string purpose "Цель мероприятия"
        int attendees_count "Количество участников"
        string status "pending, confirmed, rejected, cancelled"
        datetime created_at
    }

    BOOKING_STATUS_LOGS {
        int id PK
        int booking_id FK
        int changed_by_user_id FK
        string old_status
        string new_status
        string comment "Комментарий модератора"
        datetime changed_at
    }

    REVIEWS {
        int id PK
        int user_id FK
        int room_id FK
        int cleanliness_score "Оценка чистоты (1-5)"
        int equipment_score "Оценка оснащения (1-5)"
        int comfort_score "Оценка комфорта (1-5)"
        text comment "Текст отзыва"
        datetime created_at
    }

    NOTIFICATIONS {
        int id PK
        int user_id FK
        string title "Заголовок уведомления"
        string message "Текст сообщения"
        boolean is_read "Прочитано"
        datetime created_at
    }
```

## Описание сущностей (12 таблиц)
1. **ROLES** — справочник ролей системы (`student` — Студент, `teacher` — Преподаватель, `admin` — Администратор кампуса).
2. **USERS** — учетные записи студентов, преподавателей и администраторов с настройками профиля и уведомлений.
3. **BUILDINGS** — учебные корпуса кампуса с адресами и координатами для интерактивной схемы кампуса.
4. **ROOM_TYPES** — категории пространств (коворкинг, переговорная, компьютерный класс, лекционная) и флаг необходимости ручного согласования администратором.
5. **ROOMS** — каталог помещений с привязкой к корпусу и типу, вместимостью, этажом, условиями доступа и расчётным рейтингом.
6. **AMENITIES** — справочник оборудования и удобств (проектор, маркерная доска, рабочие ПК, ВКС-система, розетки/Wi-Fi).
7. **ROOM_AMENITIES** — связующая таблица «многие-ко-многим» между помещениями и оборудованием с указанием количества.
8. **RECURRING_RULES** — правила регулярных (повторяющихся еженедельно) бронирований для проектных команд и факультативов.
9. **BOOKINGS** — транзакционная таблица бронирований со слотами времени, статусами (`pending`, `confirmed`, `rejected`, `cancelled`) и целью визита.
10. **BOOKING_STATUS_LOGS** — журнал аудита переходов статусов каждой заявки (кто и когда подтвердил или отклонил бронь).
11. **REVIEWS** — отзывы и детализированные оценки помещений по трём критериям: чистота, оснащение, комфорт.
12. **NOTIFICATIONS** — центр уведомлений пользователя об изменении статусов заявок и напоминаниях.
