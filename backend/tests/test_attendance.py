from attendance.models import AttendanceRecord
from tests.conftest import auth_headers

URL = "/api/attendance"


def create(client, membership, service, **fields):
    body = {"service_id": service.id, "date": "2026-01-04", "headcount": 85, **fields}
    return client.post(URL, body, content_type="application/json", headers=auth_headers(membership))


def test_volunteer_records_attendance(client, member_of_a, service_a):
    response = create(client, member_of_a, service_a)

    assert response.status_code == 201
    record = AttendanceRecord.objects.get(id=response.json()["id"])
    assert record.church == member_of_a.church
    assert record.recorded_by == member_of_a.user


def test_another_church_service(client, member_of_a, service_b):
    response = create(client, member_of_a, service_b)

    assert response.status_code == 404
    assert AttendanceRecord.objects.count() == 0


def test_same_service_and_date_twice(client, member_of_a, service_a, record_a):
    response = create(client, member_of_a, service_a)

    assert response.status_code == 409


def test_negative_headcount(client, member_of_a, service_a):
    response = create(client, member_of_a, service_a, headcount=-1)

    assert response.status_code == 422


def test_list_only_shows_your_church(client, member_of_a, record_a, record_b):
    response = client.get(URL, headers=auth_headers(member_of_a))

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == record_a.id
    assert response.json()[0]["service_id"] == record_a.service_id
    assert response.json()[0]["date"] == "2026-01-04"
    assert response.json()[0]["headcount"] == record_a.headcount


def test_date_range_filter(client, member_of_a, record_a):
    response = client.get(
        URL + "?start=2026-01-01&end=2026-01-03", headers=auth_headers(member_of_a)
    )

    assert response.status_code == 200
    assert len(response.json()) == 0

    response = client.get(
        URL + "?start=2026-01-01&end=2026-01-04", headers=auth_headers(member_of_a)
    )

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_service_filter(client, member_of_a, record_b):
    response = client.get(
        URL, {"service_id": record_b.service_id}, headers=auth_headers(member_of_a)
    )

    assert response.status_code == 200
    assert len(response.json()) == 0


def test_no_token(client):
    response = client.get(URL)

    assert response.status_code == 401
