import datetime

from django.db import IntegrityError, transaction
from django.db.models import Sum
from django.db.models.functions import TruncWeek
from django.shortcuts import get_object_or_404
from django.utils import timezone
from ninja import Field, Query, Router, Schema, Status

from accounts.auth import require_role
from attendance.models import AttendanceRecord, Service
from churches.models import Membership

router = Router(tags=["attendance"])


class ServiceIn(Schema):
    name: str = Field(..., min_length=1, max_length=100)
    day_of_week: Service.Day
    start_time: datetime.time


class ServiceOut(Schema):
    id: int
    name: str
    day_of_week: int
    start_time: datetime.time
    is_active: bool


class ErrorOut(Schema):
    detail: str


class AttendanceIn(Schema):
    service_id: int
    date: datetime.date
    headcount: int = Field(..., ge=0, le=100_000)
    notes: str = ""


class AttendanceOut(Schema):
    id: int
    service_id: int
    date: datetime.date
    headcount: int
    notes: str


class AttendanceUpdate(Schema):
    headcount: int = Field(None, ge=0, le=100_000)
    notes: str = None


class WeeklyTotal(Schema):
    week_start: datetime.date
    total: int


@router.get("/services", response=list[ServiceOut])
def list_services(request):
    return Service.objects.for_church(request.church).order_by("day_of_week", "start_time")


@router.post("/services", response={201: ServiceOut, 409: ErrorOut})
def create_service(request, data: ServiceIn):
    require_role(request, Membership.Role.PASTOR, Membership.Role.STAFF)
    try:
        with transaction.atomic():
            service = Service.objects.create(
                church=request.church,
                name=data.name,
                day_of_week=data.day_of_week,
                start_time=data.start_time,
            )
    except IntegrityError:
        return Status(409, {"detail": "A service with this name already exists."})
    return Status(201, service)


@router.post("/attendance", response={201: AttendanceOut, 409: ErrorOut})
def create_attendance(request, data: AttendanceIn):
    service = get_object_or_404(Service.objects.for_church(request.church), id=data.service_id)
    try:
        with transaction.atomic():
            record = AttendanceRecord.objects.create(
                church=request.church,
                service=service,
                recorded_by=request.user,
                date=data.date,
                headcount=data.headcount,
                notes=data.notes,
            )
    except IntegrityError:
        return Status(409, {"detail": "Attendance for this service and date is already recorded."})
    return Status(201, record)


@router.get("/attendance", response=list[AttendanceOut])
def list_attendance(
    request,
    start: datetime.date | None = None,
    end: datetime.date | None = None,
    service_id: int | None = None,
):
    records = AttendanceRecord.objects.for_church(request.church)
    if start is not None:
        records = records.filter(date__gte=start)
    if end is not None:
        records = records.filter(date__lte=end)
    if service_id is not None:
        records = records.filter(service_id=service_id)
    return records.order_by("-date", "service_id")


@router.get("/attendance/summary", response=list[WeeklyTotal])
def attendance_summary(request, weeks: int = Query(12, ge=1, le=104)):
    today = timezone.localdate()
    this_monday = today - datetime.timedelta(days=today.weekday())
    first_monday = this_monday - datetime.timedelta(weeks=weeks - 1)
    return (
        AttendanceRecord.objects.for_church(request.church)
        .filter(date__gte=first_monday)
        .annotate(week_start=TruncWeek("date"))
        .values("week_start")
        .annotate(total=Sum("headcount"))
        .order_by("week_start")
    )


@router.patch("/attendance/{record_id}", response=AttendanceOut)
def update_attendance(request, record_id: int, data: AttendanceUpdate):
    require_role(request, Membership.Role.PASTOR, Membership.Role.STAFF)
    record = get_object_or_404(AttendanceRecord.objects.for_church(request.church), id=record_id)
    for field, value in data.dict(exclude_unset=True).items():
        setattr(record, field, value)
    record.save()
    return record


@router.delete("/attendance/{record_id}", response={204: None})
def delete_attendance(request, record_id: int):
    require_role(request, Membership.Role.PASTOR, Membership.Role.STAFF)
    record = get_object_or_404(AttendanceRecord.objects.for_church(request.church), id=record_id)
    record.delete()
    return Status(204, None)
