from accounts.tokens import decode_token
from tests.conftest import PASSWORD

URL = "/api/auth/login"


def login(client, **fields):
    body = {"email": "member@example.com", "password": PASSWORD, **fields}
    return client.post(URL, body, content_type="application/json")


def test_wrong_password_is_rejected(client, member_of_a):
    response = login(client, password="wrong")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


def test_unknown_email_is_rejected(client, member_of_a):
    response = login(client, email="unknown@example.com")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


def test_church_user_is_not_in_is_rejected(client, member_of_a, church_b):
    response = login(client, church="church-b")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


def test_user_without_memberships_is_rejected(client, user):
    response = login(client)

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


def test_unknown_church_slug_is_rejected(client, member_of_a):
    response = login(client, church="does-not-exist")

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


def test_single_membership_logs_in_without_slug(client, member_of_a):
    response = login(client)

    assert response.status_code == 200
    body = response.json()
    assert body["church"]["slug"] == "church-a"
    assert body["role"] == "volunteer"
    assert body["token_type"] == "bearer"
    assert body["expires_in"] > 0


def test_several_memberships_without_slug_asks_to_choose(client, member_of_a, member_of_b):
    response = login(client)

    assert response.status_code == 400
    body = response.json()
    assert body["detail"] == "Choose a church"
    slugs = {church["slug"] for church in body["churches"]}
    assert slugs == {"church-a", "church-b"}


def test_slug_picks_that_church(client, member_of_a, member_of_b):
    response = login(client, church="church-b")

    assert response.status_code == 200
    body = response.json()
    assert body["church"]["slug"] == "church-b"
    assert body["role"] == "pastor"


def test_token_is_for_the_chosen_church(client, user, member_of_a, member_of_b, church_b):
    response = login(client, church="church-b")

    claims = decode_token(response.json()["access_token"])
    assert claims["sub"] == str(user.id)
    assert claims["church"] == str(church_b.id)
