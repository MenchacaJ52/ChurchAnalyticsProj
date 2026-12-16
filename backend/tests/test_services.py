from attendance.models import Service
from tests.conftest import auth_headers

URL = "/api/services"
NEW_SERVICE = {"name": "Sunday 11am", "day_of_week": 6, "start_time": "11:00"}


def create(client, membership, **fields):
    return client.post(
        URL,
        {**NEW_SERVICE, **fields},
        content_type="application/json",
        headers=auth_headers(membership),
    )


def test_pastor_creates_service_in_own_church(client, pastor_of_a):
    response = create(client, pastor_of_a)

    assert response.status_code == 201
    service = Service.objects.get(id=response.json()["id"])
    assert service.church == pastor_of_a.church


def test_show_only_own_church_services(client, member_of_a, service_a, service_b):
    response = client.get(URL, headers=auth_headers(member_of_a))

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == service_a.id


def test_volunteer_cannot_create_service(client, member_of_a):
    response = create(client, member_of_a)

    assert response.status_code == 403


def test_duplicate_service_returns_409(client, pastor_of_a, service_a):
    response = create(client, pastor_of_a, name=service_a.name)

    assert response.status_code == 409


def test_same_name_different_church_is_ok(client, pastor_of_a, service_b):
    response = create(client, pastor_of_a, name=service_b.name)

    assert response.status_code == 201


def test_invalid_day_of_week_returns_422(client, pastor_of_a):
    response = create(client, pastor_of_a, day_of_week=7)

    assert response.status_code == 422


def test_no_token_returns_401(client):
    response = client.get(URL)

    assert response.status_code == 401


def test_staff_can_create_service(client, staff_of_a):
    response = create(client, staff_of_a)

    assert response.status_code == 201
