from datetime import time

from django.db import IntegrityError, transaction
from ninja import Field, Router, Schema, Status

from accounts.auth import require_role
from attendance.models import Service
from churches.models import Membership

router = Router(tags=["attendance"])


class ServiceIn(Schema):
    name: str = Field(..., min_length=1, max_length=100)
    day_of_week: Service.Day
    start_time: time


class ServiceOut(Schema):
    id: int
    name: str
    day_of_week: int
    start_time: time
    is_active: bool


class ErrorOut(Schema):
    detail: str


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
