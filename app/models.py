from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship
from app.database import Base


class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, nullable=False)  # student, teacher, admin
    name = Column(String(64), nullable=False)

    users = relationship("User", back_populates="role")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=False)
    full_name = Column(String(120), nullable=False)
    email = Column(String(120), unique=True, nullable=False)
    group_or_dept = Column(String(80), nullable=False)
    notify_email = Column(Boolean, default=True)
    notify_push = Column(Boolean, default=True)

    role = relationship("Role", back_populates="users")
    bookings = relationship("Booking", back_populates="user")
    reviews = relationship("Review", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
    recurring_rules = relationship("RecurringRule", back_populates="user")


class Building(Base):
    __tablename__ = "buildings"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, nullable=False)
    name = Column(String(120), nullable=False)
    address = Column(String(200), nullable=False)
    map_x = Column(Float, default=50.0)
    map_y = Column(Float, default=50.0)

    rooms = relationship("Room", back_populates="building")


class RoomType(Base):
    __tablename__ = "room_types"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, nullable=False)
    name = Column(String(64), nullable=False)
    requires_approval = Column(Boolean, default=False)

    rooms = relationship("Room", back_populates="room_type")


class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    building_id = Column(Integer, ForeignKey("buildings.id"), nullable=False)
    type_id = Column(Integer, ForeignKey("room_types.id"), nullable=False)
    room_number = Column(String(32), nullable=False)
    title = Column(String(120), nullable=False)
    floor = Column(Integer, nullable=False)
    capacity = Column(Integer, nullable=False)
    access_policy = Column(String(160), nullable=False)
    image_url = Column(String(300), nullable=False)

    building = relationship("Building", back_populates="rooms")
    room_type = relationship("RoomType", back_populates="rooms")
    room_amenities = relationship("RoomAmenity", back_populates="room", cascade="all, delete-orphan")
    bookings = relationship("Booking", back_populates="room")
    reviews = relationship("Review", back_populates="room")


class Amenity(Base):
    __tablename__ = "amenities"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(32), unique=True, nullable=False)
    name = Column(String(64), nullable=False)

    room_amenities = relationship("RoomAmenity", back_populates="amenity")


class RoomAmenity(Base):
    __tablename__ = "room_amenities"

    room_id = Column(Integer, ForeignKey("rooms.id"), primary_key=True)
    amenity_id = Column(Integer, ForeignKey("amenities.id"), primary_key=True)
    quantity = Column(Integer, default=1)

    room = relationship("Room", back_populates="room_amenities")
    amenity = relationship("Amenity", back_populates="room_amenities")


class RecurringRule(Base):
    __tablename__ = "recurring_rules"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    weekday_name = Column(String(32), nullable=False)
    start_time = Column(String(10), nullable=False)
    end_time = Column(String(10), nullable=False)
    valid_until = Column(String(20), nullable=False)
    purpose = Column(String(200), nullable=False)
    is_active = Column(Boolean, default=True)

    user = relationship("User", back_populates="recurring_rules")
    room = relationship("Room")


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    recurring_rule_id = Column(Integer, ForeignKey("recurring_rules.id"), nullable=True)
    booking_date = Column(String(20), nullable=False)  # YYYY-MM-DD
    start_time = Column(String(10), nullable=False)    # HH:MM
    end_time = Column(String(10), nullable=False)      # HH:MM
    purpose = Column(String(200), nullable=False)
    attendees_count = Column(Integer, default=1)
    status = Column(String(24), default="confirmed")   # pending, confirmed, rejected, cancelled
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="bookings")
    room = relationship("Room", back_populates="bookings")
    status_logs = relationship("BookingStatusLog", back_populates="booking", cascade="all, delete-orphan")


class BookingStatusLog(Base):
    __tablename__ = "booking_status_logs"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"), nullable=False)
    changed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    old_status = Column(String(24), nullable=True)
    new_status = Column(String(24), nullable=False)
    comment = Column(String(200), nullable=True)
    changed_at = Column(DateTime, default=datetime.utcnow)

    booking = relationship("Booking", back_populates="status_logs")
    changed_by = relationship("User")


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    room_id = Column(Integer, ForeignKey("rooms.id"), nullable=False)
    cleanliness_score = Column(Integer, nullable=False)
    equipment_score = Column(Integer, nullable=False)
    comfort_score = Column(Integer, nullable=False)
    comment = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="reviews")
    room = relationship("Room", back_populates="reviews")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(120), nullable=False)
    message = Column(String(300), nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="notifications")
