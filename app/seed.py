from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app import models


def _svg_data_uri(bg1: str, bg2: str, label: str, sublabel: str, icon_type: str) -> str:
    icons = {
        "coworking": '<rect x="60" y="95" width="120" height="12" rx="4" fill="#ffffff" opacity="0.9"/><circle cx="90" cy="75" r="14" fill="#fde047"/><circle cx="150" cy="75" r="14" fill="#93c5fd"/><rect x="210" y="65" width="130" height="75" rx="8" fill="#ffffff" opacity="0.2" stroke="#ffffff" stroke-width="2"/>',
        "computer": '<rect x="55" y="65" width="75" height="50" rx="6" fill="#0f172a" stroke="#ffffff" stroke-width="3"/><rect x="85" y="115" width="15" height="15" fill="#ffffff"/><rect x="155" y="65" width="75" height="50" rx="6" fill="#0f172a" stroke="#ffffff" stroke-width="3"/><rect x="185" y="115" width="15" height="15" fill="#ffffff"/><rect x="255" y="65" width="75" height="50" rx="6" fill="#0f172a" stroke="#ffffff" stroke-width="3"/><rect x="285" y="115" width="15" height="15" fill="#ffffff"/>',
        "meeting": '<ellipse cx="200" cy="110" rx="115" ry="26" fill="#ffffff" opacity="0.88"/><rect x="130" y="42" width="140" height="42" rx="6" fill="#1e293b" stroke="#ffffff" stroke-width="2"/><circle cx="160" cy="63" r="8" fill="#38bdf8"/><circle cx="240" cy="63" r="8" fill="#34d399"/>',
        "lecture": '<rect x="70" y="45" width="260" height="58" rx="6" fill="#ffffff" opacity="0.92"/><line x1="95" y1="65" x2="245" y2="65" stroke="#3b82f6" stroke-width="4"/><line x1="95" y1="80" x2="195" y2="80" stroke="#94a3b8" stroke-width="4"/><rect x="85" y="118" width="230" height="14" rx="4" fill="#ffffff" opacity="0.5"/>',
        "lab": '<polygon points="120,50 155,115 85,115" fill="none" stroke="#fde047" stroke-width="4"/><circle cx="230" cy="82" r="32" fill="none" stroke="#ffffff" stroke-width="4"/><line x1="210" y1="82" x2="250" y2="82" stroke="#38bdf8" stroke-width="4"/>',
        "studio": '<circle cx="140" cy="85" r="30" fill="#ef4444" opacity="0.85"/><polygon points="133,73 155,85 133,97" fill="#ffffff"/><rect x="200" y="55" width="130" height="62" rx="8" fill="#ffffff" opacity="0.22" stroke="#ffffff" stroke-width="2"/>',
    }
    icon_svg = icons.get(icon_type, icons["coworking"])
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 200">
      <defs>
        <linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="{bg1}"/>
          <stop offset="100%" stop-color="{bg2}"/>
        </linearGradient>
      </defs>
      <rect width="400" height="200" fill="url(#g)"/>
      {icon_svg}
      <text x="24" y="166" font-family="sans-serif" font-size="18" font-weight="bold" fill="#ffffff">{label}</text>
      <text x="24" y="186" font-family="sans-serif" font-size="12" fill="#e2e8f0">{sublabel}</text>
    </svg>'''
    import urllib.parse
    return "data:image/svg+xml;utf8," + urllib.parse.quote(svg)


def seed_database(db: Session):
    if db.query(models.Role).first():
        return

    # 1. Roles
    r_student = models.Role(code="student", name="Студент")
    r_teacher = models.Role(code="teacher", name="Преподаватель")
    r_admin = models.Role(code="admin", name="Администратор кампуса")
    db.add_all([r_student, r_teacher, r_admin])
    db.flush()

    # 2. Users (diverse realistic names)
    u1 = models.User(
        role_id=r_student.id,
        full_name="Соколов Артём Максимович",
        email="a.sokolov@urfu.me",
        group_or_dept="РИ-230914 (Программная инженерия)",
        notify_email=True,
        notify_push=True,
    )
    u2 = models.User(
        role_id=r_teacher.id,
        full_name="Лебедева Елена Викторовна",
        email="e.v.lebedeva@urfu.ru",
        group_or_dept="Кафедра информационных технологий и систем управления",
        notify_email=True,
        notify_push=True,
    )
    u3 = models.User(
        role_id=r_admin.id,
        full_name="Морозов Дмитрий Сергеевич",
        email="d.s.morozov@urfu.ru",
        group_or_dept="Дирекция по управлению кампусом и аудиторным фондом",
        notify_email=True,
        notify_push=True,
    )
    u4 = models.User(
        role_id=r_student.id,
        full_name="Крылова Валерия Андреевна",
        email="v.krylova@urfu.me",
        group_or_dept="РИ-320910 (Прикладная информатика)",
        notify_email=True,
        notify_push=False,
    )
    db.add_all([u1, u2, u3, u4])
    db.flush()

    # 3. Buildings
    b_irit = models.Building(
        code="ИРИТ-РТФ",
        name="Институт радиоэлектроники и информационных технологий",
        address="ул. Мира, 32",
        map_x=28.0,
        map_y=36.0,
    )
    b_guk = models.Building(
        code="ГУК",
        name="Главный учебный корпус",
        address="ул. Мира, 19",
        map_x=54.0,
        map_y=52.0,
    )
    b_ugi = models.Building(
        code="УГИ",
        name="Уральский гуманитарный институт",
        address="пр. Ленина, 51",
        map_x=78.0,
        map_y=30.0,
    )
    db.add_all([b_irit, b_guk, b_ugi])
    db.flush()

    # 4. Room Types
    t_cowork = models.RoomType(
        code="coworking", name="Коворкинг", requires_approval=False
    )
    t_meeting = models.RoomType(
        code="meeting", name="Переговорная", requires_approval=False
    )
    t_comp = models.RoomType(
        code="computer_lab", name="Компьютерный класс", requires_approval=True
    )
    t_lecture = models.RoomType(
        code="lecture", name="Лекционная аудитория", requires_approval=True
    )
    db.add_all([t_cowork, t_meeting, t_comp, t_lecture])
    db.flush()

    # 5. Amenities
    a_proj = models.Amenity(code="projector", name="Лазерный проектор 4K")
    a_board = models.Amenity(code="whiteboard", name="Маркерная доска / флипчарт")
    a_pc = models.Amenity(code="pc", name="Рабочие станции (ПК)")
    a_vc = models.Amenity(code="vc_system", name="Система ВКС и микрофоны")
    a_power = models.Amenity(code="sockets", name="Розеточные блоки и Wi-Fi 6")
    db.add_all([a_proj, a_board, a_pc, a_vc, a_power])
    db.flush()

    # 6. Rooms
    rooms_data = [
        (
            b_irit.id, t_cowork.id, "Р-314", "Коворкинг «Точка кипения ИРИТ»", 3, 24,
            "Авто-бронь по студенческому пропуску (08:00–21:00)",
            _svg_data_uri("#2563eb", "#1d4ed8", "Р-314 • Коворкинг ИРИТ", "24 места • Wi-Fi 6 • Флипчарты", "coworking"),
            [(a_board, 2), (a_power, 12)],
        ),
        (
            b_irit.id, t_comp.id, "Р-241", "Лаборатория программной инженерии", 2, 18,
            "Требуется согласование администратора корпуса",
            _svg_data_uri("#0f766e", "#115e59", "Р-241 • Компьютерный класс", "18 ПК (Core i7 / 32GB RAM) • Проектор", "computer"),
            [(a_pc, 18), (a_proj, 1), (a_board, 1), (a_power, 18)],
        ),
        (
            b_irit.id, t_meeting.id, "Р-402", "Проектная переговорная «Альфа»", 4, 10,
            "Авто-бронь для проектных команд от 2 человек",
            _svg_data_uri("#4f46e5", "#3730a3", "Р-402 • Переговорная Альфа", "10 мест • ВКС • Маркерная стена", "meeting"),
            [(a_vc, 1), (a_board, 1), (a_power, 6)],
        ),
        (
            b_guk.id, t_lecture.id, "ГУК-305", "Поточная мультимедийная аудитория", 3, 80,
            "Только для мероприятий и открытых лекций (одобрение админа)",
            _svg_data_uri("#b45309", "#92400e", "ГУК-305 • Мультимедийный зал", "80 мест • 4K Проектор • ВКС-комплекс", "lecture"),
            [(a_proj, 1), (a_vc, 1), (a_board, 1), (a_power, 10)],
        ),
        (
            b_guk.id, t_meeting.id, "ГУК-118", "Переговорная студенческого совета", 1, 12,
            "Авто-бронь до 4 часов в день",
            _svg_data_uri("#0369a1", "#075985", "ГУК-118 • Переговорная", "12 мест • Проектор • Маркерная доска", "meeting"),
            [(a_proj, 1), (a_board, 1), (a_power, 8)],
        ),
        (
            b_ugi.id, t_cowork.id, "Л-210", "Тихий читальный коворкинг «Атриум»", 2, 30,
            "Авто-бронь, соблюдение тихого режима",
            _svg_data_uri("#6d28d9", "#5b21b6", "Л-210 • Коворкинг Атриум", "30 мест • Индивидуальные розетки", "studio"),
            [(a_power, 20), (a_board, 1)],
        ),
    ]

    created_rooms = []
    for b_id, t_id, num, title, floor, cap, policy, img, am_list in rooms_data:
        room = models.Room(
            building_id=b_id,
            type_id=t_id,
            room_number=num,
            title=title,
            floor=floor,
            capacity=cap,
            access_policy=policy,
            image_url=img,
        )
        db.add(room)
        db.flush()
        for am_obj, qty in am_list:
            db.add(models.RoomAmenity(room_id=room.id, amenity_id=am_obj.id, quantity=qty))
        created_rooms.append(room)

    db.flush()

    # 7. Reviews
    reviews_seed = [
        (u1.id, created_rooms[0].id, 5, 5, 5, "Отличный коворкинг: много розеток, быстрый Wi-Fi и удобные пуфы для командного брейншторма."),
        (u4.id, created_rooms[0].id, 5, 4, 5, "Часто собираемся здесь перед сдачей спринтов. Маркеры на доске свежие."),
        (u2.id, created_rooms[1].id, 5, 5, 4, "Все 18 машин в рабочем состоянии, Docker и IDE запускаются без задержек."),
        (u1.id, created_rooms[2].id, 5, 5, 5, "Идеальная звукоизоляция и камера для созвонов с заказчиком проекта."),
        (u4.id, created_rooms[3].id, 4, 5, 4, "Проводили хакатон-питч, звук и проектор на высоте."),
        (u2.id, created_rooms[4].id, 5, 4, 4, "Удобное расположение на 1 этаже ГУК."),
        (u1.id, created_rooms[5].id, 5, 5, 5, "Лучшее место для спокойной подготовки к экзаменам."),
    ]
    for uid, rid, c_s, e_s, cm_s, txt in reviews_seed:
        db.add(
            models.Review(
                user_id=uid,
                room_id=rid,
                cleanliness_score=c_s,
                equipment_score=e_s,
                comfort_score=cm_s,
                comment=txt,
            )
        )

    # 8. Recurring Rule
    rec_rule = models.RecurringRule(
        user_id=u1.id,
        room_id=created_rooms[2].id,
        weekday_name="Каждый понедельник",
        start_time="16:00",
        end_time="17:30",
        valid_until="2026-12-25",
        purpose="Еженедельный стендап команды проектного практикума",
        is_active=True,
    )
    db.add(rec_rule)
    db.flush()

    # 9. Bookings + Status Logs
    today_str = datetime.now().strftime("%Y-%m-%d")
    tomorrow_str = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d")

    b1 = models.Booking(
        user_id=u1.id,
        room_id=created_rooms[0].id,
        booking_date=today_str,
        start_time="12:00",
        end_time="13:30",
        purpose="Проектирование архитектуры БД для CampusSpace",
        attendees_count=5,
        status="confirmed",
    )
    b2 = models.Booking(
        user_id=u4.id,
        room_id=created_rooms[1].id,
        booking_date=today_str,
        start_time="14:00",
        end_time="16:00",
        purpose="Тестирование нагрузочных скриптов в компьютерном классе",
        attendees_count=12,
        status="pending",
    )
    b3 = models.Booking(
        user_id=u2.id,
        room_id=created_rooms[3].id,
        booking_date=tomorrow_str,
        start_time="10:00",
        end_time="12:00",
        purpose="Открытый мастер-класс по современным веб-фреймворкам",
        attendees_count=45,
        status="confirmed",
    )
    b4 = models.Booking(
        user_id=u1.id,
        room_id=created_rooms[2].id,
        recurring_rule_id=rec_rule.id,
        booking_date=tomorrow_str,
        start_time="16:00",
        end_time="17:30",
        purpose="Еженедельный стендап команды проектного практикума",
        attendees_count=4,
        status="confirmed",
    )
    db.add_all([b1, b2, b3, b4])
    db.flush()

    db.add_all([
        models.BookingStatusLog(
            booking_id=b1.id, changed_by_user_id=u1.id, old_status=None,
            new_status="confirmed", comment="Автоматическое подтверждение системой"
        ),
        models.BookingStatusLog(
            booking_id=b2.id, changed_by_user_id=u4.id, old_status=None,
            new_status="pending", comment="Ожидает проверки администратором корпуса"
        ),
        models.BookingStatusLog(
            booking_id=b3.id, changed_by_user_id=u3.id, old_status="pending",
            new_status="confirmed", comment="Одобрено дирекцией кампуса"
        ),
        models.BookingStatusLog(
            booking_id=b4.id, changed_by_user_id=u1.id, old_status=None,
            new_status="confirmed", comment="Создано по регулярному расписанию"
        ),
    ])

    # 10. Notifications
    db.add_all([
        models.Notification(
            user_id=u1.id,
            title="Бронирование Р-314 подтверждено",
            message=f"Ваша бронь в Коворкинге «Точка кипения ИРИТ» на {today_str} (12:00–13:30) активна.",
            is_read=False,
        ),
        models.Notification(
            user_id=u1.id,
            title="Напоминание о регулярной встрече",
            message=f"Завтра ({tomorrow_str}) в 16:00 забронирована переговорная Р-402.",
            is_read=False,
        ),
        models.Notification(
            user_id=u3.id,
            title="Новая заявка на согласование (Р-241)",
            message=f"Студент Крылова В.А. запросила компьютерный класс Р-241 на {today_str} (14:00–16:00).",
            is_read=False,
        ),
    ])

    db.commit()
