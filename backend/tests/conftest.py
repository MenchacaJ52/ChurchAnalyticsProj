from datetime import date, time

import pytest

from accounts.models import User
from accounts.tokens import create_token
from attendance.models import AttendanceRecord, Service
from churches.models import Church, Membership

PASSWORD = "right-pass-123"


@pytest.fixture
def church_a(db):
    return Church.objects.create(name="Church A")


@pytest.fixture
def church_b(db):
    return Church.objects.create(name="Church B")


@pytest.fixture
def user(db):
    return User.objects.create_user(email="member@example.com", password=PASSWORD)


@pytest.fixture
def member_of_a(db, user, church_a):
    return Membership.objects.create(user=user, church=church_a)


@pytest.fixture
def member_of_b(db, user, church_b):
    return Membership.objects.create(user=user, church=church_b, role=Membership.Role.PASTOR)


@pytest.fixture
def pastor_of_a(church_a):
    pastor = User.objects.create_user(email="pastor-a@example.com", password=PASSWORD)
    return Membership.objects.create(user=pastor, church=church_a, role=Membership.Role.PASTOR)


@pytest.fixture
def outsider_in_b(db, church_b):
    outsider = User.objects.create_user(email="outsider-b@example.com", password=PASSWORD)
    return Membership.objects.create(user=outsider, church=church_b)


@pytest.fixture
def service_a(church_a):
    return Service.objects.create(
        church=church_a, name="Sunday 9am", day_of_week=Service.Day.SUNDAY, start_time=time(9, 0)
    )


@pytest.fixture
def service_b(church_b):
    return Service.objects.create(
        church=church_b,
        name="Saturday 6pm",
        day_of_week=Service.Day.SATURDAY,
        start_time=time(18, 0),
    )


@pytest.fixture
def record_a(service_a):
    return AttendanceRecord.objects.create(
        church=service_a.church, service=service_a, date=date(2026, 1, 4), headcount=120
    )


@pytest.fixture
def record_b(service_b):
    return AttendanceRecord.objects.create(
        church=service_b.church, service=service_b, date=date(2026, 1, 3), headcount=80
    )


@pytest.fixture
def staff_of_a(church_a):
    staff = User.objects.create_user(email="staff-a@example.com", password=PASSWORD)
    return Membership.objects.create(user=staff, church=church_a, role=Membership.Role.STAFF)


def auth_headers(membership):
    token = create_token(membership.user, membership.church)
    return {"Authorization": f"Bearer {token}"}
