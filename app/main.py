from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import engine, Base, get_db, SessionLocal
from app import models, schemas
from app.seed import seed_database

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CampusSpace API — Система бронирования учебных пространств",
    description="REST API для каталога аудиторий, интерактивного календаря слотов, многоролевого бронирования (студент, преподаватель, администратор), рейтингов и уведомлений.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory="static"), name="static")


@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()


def _serialize_room(room: models.Room) -> schemas.RoomOut:
    reviews = room.reviews
    if reviews:
        total = sum(
            (r.cleanliness_score + r.equipment_score + r.comfort_score) / 3.0
            for r in reviews
        )
        avg_rating = round(total / len(reviews), 2)
    else:
        avg_rating = 5.0

    amenities = [
        schemas.AmenityOut(
            code=ra.amenity.code,
            name=ra.amenity.name,
            quantity=ra.quantity,
        )
        for ra in room.room_amenities
    ]

    return schemas.RoomOut(
        id=room.id,
        building_code=room.building.code,
        building_name=room.building.name,
        type_code=room.room_type.code,
        type_name=room.room_type.name,
        requires_approval=room.room_type.requires_approval,
        room_number=room.room_number,
        title=room.title,
        floor=room.floor,
        capacity=room.capacity,
        access_policy=room.access_policy,
        image_url=room.image_url,
        avg_rating=avg_rating,
        reviews_count=len(reviews),
        amenities=amenities,
    )


def _serialize_booking(b: models.Booking) -> schemas.BookingOut:
    logs = [
        schemas.StatusLogOut(
            old_status=lg.old_status,
            new_status=lg.new_status,
            changed_by=lg.changed_by.full_name,
            comment=lg.comment,
            changed_at=lg.changed_at.strftime("%Y-%m-%d %H:%M"),
        )
        for lg in b.status_logs
    ]
    return schemas.BookingOut(
        id=b.id,
        user_id=b.user_id,
        user_name=b.user.full_name,
        user_group=b.user.group_or_dept,
        room_id=b.room_id,
        room_number=b.room.room_number,
        room_title=b.room.title,
        building_code=b.room.building.code,
        booking_date=b.booking_date,
        start_time=b.start_time,
        end_time=b.end_time,
        purpose=b.purpose,
        attendees_count=b.attendees_count,
        status=b.status,
        requires_approval=b.room.room_type.requires_approval,
        logs=logs,
    )


@app.get("/", include_in_schema=False)
def read_index():
    return FileResponse("static/index.html")


@app.get("/api/users", tags=["Пользователи и роли"])
def list_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return [
        {
            "id": u.id,
            "role_code": u.role.code,
            "role_name": u.role.name,
            "full_name": u.full_name,
            "email": u.email,
            "group_or_dept": u.group_or_dept,
            "notify_email": u.notify_email,
            "notify_push": u.notify_push,
        }
        for u in users
    ]


@app.patch("/api/users/{user_id}/profile", tags=["Пользователи и роли"])
def update_user_profile(
    user_id: int, payload: schemas.UserProfileUpdate, db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    user.group_or_dept = payload.group_or_dept
    user.notify_email = payload.notify_email
    user.notify_push = payload.notify_push
    db.commit()
    return {"status": "ok", "message": "Настройки профиля обновлены"}


@app.get("/api/buildings", tags=["Кампус и помещения"])
def list_buildings(db: Session = Depends(get_db)):
    buildings = db.query(models.Building).all()
    return [
        {
            "id": b.id,
            "code": b.code,
            "name": b.name,
            "address": b.address,
            "map_x": b.map_x,
            "map_y": b.map_y,
            "rooms_count": len(b.rooms),
        }
        for b in buildings
    ]


@app.get("/api/rooms", response_model=List[schemas.RoomOut], tags=["Кампус и помещения"])
def search_rooms(
    q: Optional[str] = Query(None, description="Поиск по номеру или названию"),
    building: Optional[str] = Query(None, description="Код корпуса (ИРИТ-РТФ, ГУК, УГИ)"),
    room_type: Optional[str] = Query(None, description="Тип помещения (coworking, meeting, computer_lab, lecture)"),
    min_capacity: Optional[int] = Query(None, ge=1, description="Минимальная вместимость"),
    amenity: Optional[str] = Query(None, description="Код оборудования (projector, whiteboard, pc, vc_system, sockets)"),
    approval_mode: Optional[str] = Query(None, description="auto или manual"),
    db: Session = Depends(get_db),
):
    rooms = db.query(models.Room).all()
    result = []
    for r in rooms:
        if q:
            ql = q.lower()
            if ql not in r.title.lower() and ql not in r.room_number.lower() and ql not in r.access_policy.lower():
                continue
        if building and r.building.code != building:
            continue
        if room_type and r.room_type.code != room_type:
            continue
        if min_capacity and r.capacity < min_capacity:
            continue
        if amenity:
            codes = {ra.amenity.code for ra in r.room_amenities}
            if amenity not in codes:
                continue
        if approval_mode == "auto" and r.room_type.requires_approval:
            continue
        if approval_mode == "manual" and not r.room_type.requires_approval:
            continue
        result.append(_serialize_room(r))
    return result


@app.get("/api/rooms/{room_id}/slots", response_model=List[schemas.SlotOut], tags=["Календарь и слоты"])
def get_room_slots(
    room_id: int,
    date: str = Query(..., description="Дата в формате YYYY-MM-DD"),
    db: Session = Depends(get_db),
):
    room = db.query(models.Room).filter(models.Room.id == room_id).first()
    if not room:
        raise HTTPException(status_code=404, detail="Помещение не найдено")

    standard_slots = [
        ("08:30", "10:00"),
        ("10:00", "11:30"),
        ("12:00", "13:30"),
        ("14:00", "16:00"),
        ("16:00", "17:30"),
        ("18:00", "20:00"),
    ]

    active_bookings = (
        db.query(models.Booking)
        .filter(
            models.Booking.room_id == room_id,
            models.Booking.booking_date == date,
            models.Booking.status.in_(["confirmed", "pending"]),
        )
        .all()
    )

    slots_out = []
    for st, en in standard_slots:
        matched = None
        for b in active_bookings:
            if not (en <= b.start_time or st >= b.end_time):
                matched = b
                break
        if matched:
            slots_out.append(
                schemas.SlotOut(
                    start_time=st,
                    end_time=en,
                    is_available=False,
                    booked_by=matched.user.full_name,
                    purpose=matched.purpose,
                    status=matched.status,
                )
            )
        else:
            slots_out.append(
                schemas.SlotOut(start_time=st, end_time=en, is_available=True)
            )
    return slots_out


@app.post("/api/bookings", response_model=schemas.BookingOut, tags=["Бронирования"])
def create_booking(payload: schemas.BookingCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == payload.user_id).first()
    room = db.query(models.Room).filter(models.Room.id == payload.room_id).first()
    if not user or not room:
        raise HTTPException(status_code=404, detail="Пользователь или помещение не найдены")

    if payload.attendees_count > room.capacity:
        raise HTTPException(
            status_code=400,
            detail=f"Превышена вместимость помещения (максимум {room.capacity} чел.)",
        )

    # Проверка пересечения слотов
    existing = (
        db.query(models.Booking)
        .filter(
            models.Booking.room_id == room.id,
            models.Booking.booking_date == payload.booking_date,
            models.Booking.status.in_(["confirmed", "pending"]),
        )
        .all()
    )
    for b in existing:
        if not (payload.end_time <= b.start_time or payload.start_time >= b.end_time):
            raise HTTPException(
                status_code=409,
                detail=f"Выбранный интервал пересекается с существующей бронью ({b.start_time}–{b.end_time})",
            )

    # Логика согласования: админ и авто-аудитории получают confirmed, спец-помещения -> pending
    needs_moderation = room.room_type.requires_approval and user.role.code != "admin"
    initial_status = "pending" if needs_moderation else "confirmed"

    rec_rule_id = None
    if payload.is_recurring:
        rule = models.RecurringRule(
            user_id=user.id,
            room_id=room.id,
            weekday_name="Еженедельно (по выбранному дню)",
            start_time=payload.start_time,
            end_time=payload.end_time,
            valid_until=payload.valid_until or "2026-12-30",
            purpose=payload.purpose,
            is_active=True,
        )
        db.add(rule)
        db.flush()
        rec_rule_id = rule.id

    booking = models.Booking(
        user_id=user.id,
        room_id=room.id,
        recurring_rule_id=rec_rule_id,
        booking_date=payload.booking_date,
        start_time=payload.start_time,
        end_time=payload.end_time,
        purpose=payload.purpose,
        attendees_count=payload.attendees_count,
        status=initial_status,
    )
    db.add(booking)
    db.flush()

    log_comment = (
        "Отправлено на согласование администратору кампуса"
        if initial_status == "pending"
        else "Автоматически подтверждено системой"
    )
    db.add(
        models.BookingStatusLog(
            booking_id=booking.id,
            changed_by_user_id=user.id,
            old_status=None,
            new_status=initial_status,
            comment=log_comment,
        )
    )

    # Уведомление пользователю
    db.add(
        models.Notification(
            user_id=user.id,
            title=f"Заявка #{booking.id}: {room.room_number}",
            message=f"Статус бронирования на {payload.booking_date} ({payload.start_time}–{payload.end_time}): {initial_status}.",
            is_read=False,
        )
    )

    # Если требуется модерация — уведомить администраторов
    if initial_status == "pending":
        admins = (
            db.query(models.User)
            .join(models.Role)
            .filter(models.Role.code == "admin")
            .all()
        )
        for adm in admins:
            db.add(
                models.Notification(
                    user_id=adm.id,
                    title=f"Требуется одобрение: {room.room_number}",
                    message=f"{user.full_name} запросил(а) {room.title} на {payload.booking_date} ({payload.start_time}–{payload.end_time}).",
                    is_read=False,
                )
            )

    db.commit()
    db.refresh(booking)
    return _serialize_booking(booking)


@app.get("/api/bookings", response_model=List[schemas.BookingOut], tags=["Бронирования"])
def list_bookings(
    user_id: Optional[int] = Query(None, description="Фильтр по пользователю (для ЛК)"),
    status: Optional[str] = Query(None, description="Фильтр по статусу"),
    db: Session = Depends(get_db),
):
    query = db.query(models.Booking).order_by(models.Booking.id.desc())
    if user_id:
        query = query.filter(models.Booking.user_id == user_id)
    if status:
        query = query.filter(models.Booking.status == status)
    return [_serialize_booking(b) for b in query.all()]


@app.patch("/api/bookings/{booking_id}/status", response_model=schemas.BookingOut, tags=["Бронирования"])
def update_booking_status(
    booking_id: int,
    payload: schemas.BookingStatusUpdate,
    db: Session = Depends(get_db),
):
    booking = db.query(models.Booking).filter(models.Booking.id == booking_id).first()
    actor = db.query(models.User).filter(models.User.id == payload.admin_user_id).first()
    if not booking or not actor:
        raise HTTPException(status_code=404, detail="Заявка или пользователь не найдены")

    if payload.status in ("confirmed", "rejected") and actor.role.code != "admin":
        raise HTTPException(status_code=403, detail="Подтверждать или отклонять заявки может только администратор")

    old_st = booking.status
    booking.status = payload.status

    db.add(
        models.BookingStatusLog(
            booking_id=booking.id,
            changed_by_user_id=actor.id,
            old_status=old_st,
            new_status=payload.status,
            comment=payload.comment or f"Статус изменён на {payload.status}",
        )
    )

    status_labels = {
        "confirmed": "одобрена",
        "rejected": "отклонена",
        "cancelled": "отменена",
    }
    db.add(
        models.Notification(
            user_id=booking.user_id,
            title=f"Заявка #{booking.id} {status_labels.get(payload.status, payload.status)}",
            message=f"Аудитория {booking.room.room_number} ({booking.booking_date} {booking.start_time}–{booking.end_time}). {payload.comment or ''}",
            is_read=False,
        )
    )

    db.commit()
    db.refresh(booking)
    return _serialize_booking(booking)


@app.get("/api/rooms/{room_id}/reviews", response_model=List[schemas.ReviewOut], tags=["Отзывы и рейтинги"])
def get_room_reviews(room_id: int, db: Session = Depends(get_db)):
    reviews = (
        db.query(models.Review)
        .filter(models.Review.room_id == room_id)
        .order_by(models.Review.id.desc())
        .all()
    )
    return [
        schemas.ReviewOut(
            id=r.id,
            author_name=r.user.full_name,
            author_group=r.user.group_or_dept,
            cleanliness_score=r.cleanliness_score,
            equipment_score=r.equipment_score,
            comfort_score=r.comfort_score,
            avg_score=round((r.cleanliness_score + r.equipment_score + r.comfort_score) / 3.0, 1),
            comment=r.comment,
            created_at=r.created_at.strftime("%Y-%m-%d %H:%M"),
        )
        for r in reviews
    ]


@app.post("/api/reviews", response_model=schemas.ReviewOut, tags=["Отзывы и рейтинги"])
def create_review(payload: schemas.ReviewCreate, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.id == payload.user_id).first()
    room = db.query(models.Room).filter(models.Room.id == payload.room_id).first()
    if not user or not room:
        raise HTTPException(status_code=404, detail="Пользователь или помещение не найдены")

    rev = models.Review(
        user_id=user.id,
        room_id=room.id,
        cleanliness_score=payload.cleanliness_score,
        equipment_score=payload.equipment_score,
        comfort_score=payload.comfort_score,
        comment=payload.comment,
    )
    db.add(rev)
    db.commit()
    db.refresh(rev)
    return schemas.ReviewOut(
        id=rev.id,
        author_name=user.full_name,
        author_group=user.group_or_dept,
        cleanliness_score=rev.cleanliness_score,
        equipment_score=rev.equipment_score,
        comfort_score=rev.comfort_score,
        avg_score=round((rev.cleanliness_score + rev.equipment_score + rev.comfort_score) / 3.0, 1),
        comment=rev.comment,
        created_at=rev.created_at.strftime("%Y-%m-%d %H:%M"),
    )


@app.get("/api/users/{user_id}/notifications", response_model=List[schemas.NotificationOut], tags=["Личный кабинет"])
def get_user_notifications(user_id: int, db: Session = Depends(get_db)):
    notifs = (
        db.query(models.Notification)
        .filter(models.Notification.user_id == user_id)
        .order_by(models.Notification.id.desc())
        .all()
    )
    return [
        schemas.NotificationOut(
            id=n.id,
            title=n.title,
            message=n.message,
            is_read=n.is_read,
            created_at=n.created_at.strftime("%Y-%m-%d %H:%M"),
        )
        for n in notifs
    ]


@app.post("/api/users/{user_id}/notifications/read-all", tags=["Личный кабинет"])
def mark_notifications_read(user_id: int, db: Session = Depends(get_db)):
    db.query(models.Notification).filter(models.Notification.user_id == user_id).update(
        {"is_read": True}
    )
    db.commit()
    return {"status": "ok"}


@app.get("/api/users/{user_id}/recurring", response_model=List[schemas.RecurringRuleOut], tags=["Личный кабинет"])
def get_user_recurring_rules(user_id: int, db: Session = Depends(get_db)):
    rules = (
        db.query(models.RecurringRule)
        .filter(models.RecurringRule.user_id == user_id)
        .all()
    )
    return [
        schemas.RecurringRuleOut(
            id=r.id,
            room_number=r.room.room_number,
            room_title=r.room.title,
            building_code=r.room.building.code,
            weekday_name=r.weekday_name,
            start_time=r.start_time,
            end_time=r.end_time,
            valid_until=r.valid_until,
            purpose=r.purpose,
            is_active=r.is_active,
        )
        for r in rules
    ]


@app.patch("/api/recurring/{rule_id}/toggle", tags=["Личный кабинет"])
def toggle_recurring_rule(rule_id: int, db: Session = Depends(get_db)):
    rule = db.query(models.RecurringRule).filter(models.RecurringRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="Правило не найдено")
    rule.is_active = not rule.is_active
    db.commit()
    return {"id": rule.id, "is_active": rule.is_active}
