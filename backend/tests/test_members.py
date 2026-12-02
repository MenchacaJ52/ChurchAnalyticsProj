from tests.conftest import auth_headers

URL = "/api/members"


def test_pastor_sees_own_church_members(client, pastor_of_a, member_of_a):
    response = client.get(URL, headers=auth_headers(pastor_of_a))

    assert response.status_code == 200
    emails = {m["email"] for m in response.json()}
    assert emails == {"pastor-a@example.com", "member@example.com"}


def test_cross_tenant_access_is_denied(client, pastor_of_a, outsider_in_b):
    response = client.get(URL, headers=auth_headers(pastor_of_a))

    assert response.status_code == 200
    emails = {m["email"] for m in response.json()}
    assert "outsider-b@example.com" not in emails


def test_volunteer_cannot_see_members(client, member_of_a):
    response = client.get(URL, headers=auth_headers(member_of_a))

    assert response.status_code == 403
    assert response.json() == {"detail": "You do not have permission to access this resource."}


def test_no_token_returns_401(client, member_of_a):
    response = client.get(URL)

    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_pastor_elsewhere_is_still_volunteer_here(client, member_of_a, member_of_b):
    response = client.get(URL, headers=auth_headers(member_of_a))

    assert response.status_code == 403


def test_response_has_no_private_fields(client, pastor_of_a):
    response = client.get(URL, headers=auth_headers(pastor_of_a))

    assert response.status_code == 200
    for member in response.json():
        assert set(member) == {"id", "email", "role", "created_at"}
