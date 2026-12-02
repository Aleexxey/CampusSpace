from typing import List, Optional
from pydantic import BaseModel, Field


class AmenityOut(BaseModel):
    code: str
    name: str
    quantity: int


class ReviewOut(BaseModel):
    id: int
    author_name: str
    author_group: str
    cleanliness_score: int
    equipment_score: int
    comfort_score: int
    avg_score: float
    comment: str
    created_at: str


class RoomOut(BaseModel):
    id: int
    building_code: str
    building_name: str
    type_code: str
    type_name: str
    requires_approval: bool
    room_number: str
    title: str
    floor: int
    capacity: int
    access_policy: str
    image_url: str
    avg_rating: float
    reviews_count: int
    amenities: List[AmenityOut]


class SlotOut(BaseModel):
    start_time: str
    end_time: str
    is_available: bool
    booked_by: Optional[str] = None
    purpose: Optional[str] = None
    status: Optional[str] = None


class BookingCreate(BaseModel):
    user_id: int
    room_id: int
    booking_date: str = Field(..., example="2026-11-16")
    start_time: str = Field(..., example="10:00")
    end_time: str = Field(..., example="11:30")
    purpose: str = Field(..., min_length=3, example="Подготовка к защите по Проектному практикуму")
    attendees_count: int = Field(default=4, ge=1)
    is_recurring: bool = False
    valid_until: Optional[str] = None


class BookingStatusUpdate(BaseModel):
    admin_user_id: int
    status: str = Field(..., pattern="^(confirmed|rejected|cancelled)$")
    comment: Optional[str] = None


class StatusLogOut(BaseModel):
    old_status: Optional[str]
    new_status: str
    changed_by: str
    comment: Optional[str]
    changed_at: str


class BookingOut(BaseModel):
    id: int
    user_id: int
    user_name: str
    user_group: str
    room_id: int
    room_number: str
    room_title: str
    building_code: str
    booking_date: str
    start_time: str
    end_time: str
    purpose: str
    attendees_count: int
    status: str
    requires_approval: bool
    logs: List[StatusLogOut]


class ReviewCreate(BaseModel):
    user_id: int
    room_id: int
    cleanliness_score: int = Field(..., ge=1, le=5)
    equipment_score: int = Field(..., ge=1, le=5)
    comfort_score: int = Field(..., ge=1, le=5)
    comment: str = Field(..., min_length=3)


class UserProfileUpdate(BaseModel):
    group_or_dept: str
    notify_email: bool
    notify_push: bool


class NotificationOut(BaseModel):
    id: int
    title: str
    message: str
    is_read: bool
    created_at: str


class RecurringRuleOut(BaseModel):
    id: int
    room_number: str
    room_title: str
    building_code: str
    weekday_name: str
    start_time: str
    end_time: str
    valid_until: str
    purpose: str
    is_active: bool
