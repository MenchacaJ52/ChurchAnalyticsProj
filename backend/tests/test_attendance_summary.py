from datetime import timedelta

from django.utils import timezone

from attendance.models import AttendanceRecord
from tests.conftest import auth_headers

URL = "/api/attendance/summary"


def monday(weeks_ago=0):
    today = timezone.localdate()
    return today - timedelta(days=today.weekday(), weeks=weeks_ago)


def add_record(service, date, headcount):
    return AttendanceRecord.objects.create(
        church=service.church, service=service, date=date, headcount=headcount
    )


def get_summary(client, membership, **params):
    return client.get(URL, params, headers=auth_headers(membership))


def test_adds_up_records_in_the_same_week(client, member_of_a, service_a):
    add_record(service_a, monday(1) + timedelta(days=5), 100)  # Saturday
    add_record(service_a, monday(1) + timedelta(days=6), 150)  # Sunday

    response = get_summary(client, member_of_a)

    assert response.status_code == 200
    assert response.json() == [{"week_start": monday(1).isoformat(), "total": 250}]


def test_sunday_and_next_monday_are_in_different_weeks(client, member_of_a, service_a):
    add_record(service_a, monday(1) + timedelta(days=6), 100)  # Sunday
    add_record(service_a, monday(0), 150)  # Monday

    response = get_summary(client, member_of_a)

    assert response.status_code == 200
    assert response.json() == [
        {"week_start": monday(1).isoformat(), "total": 100},
        {"week_start": monday(0).isoformat(), "total": 150},
    ]


def test_only_shows_your_church(client, member_of_a, service_a, service_b):
    add_record(service_a, monday(1), 100)
    add_record(service_b, monday(1), 150)

    response = get_summary(client, member_of_a)

    assert response.status_code == 200
    assert response.json() == [{"week_start": monday(1).isoformat(), "total": 100}]


def test_weeks_param_limits(client, member_of_a, service_a):
    add_record(service_a, monday(1), 100)
    add_record(service_a, monday(2), 150)
    add_record(service_a, monday(3), 200)

    response = get_summary(client, member_of_a, weeks=2)

    assert response.status_code == 200
    assert response.json() == [{"week_start": monday(1).isoformat(), "total": 100}]


def test_weeks_param_too_low(client, member_of_a):
    response = get_summary(client, member_of_a, weeks=0)

    assert response.status_code == 422


def test_no_token_returns_401(client):
    response = client.get(URL)

    assert response.status_code == 401
