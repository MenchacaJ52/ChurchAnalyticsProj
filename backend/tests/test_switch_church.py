from accounts.tokens import decode_token
from tests.conftest import auth_headers

URL = "/api/auth/switch-church"


def switch(client, membership, church):
    return client.post(
        URL, {"church": church}, content_type="application/json", headers=auth_headers(membership)
    )


def test_switch_to_church_you_belong_to(client, member_of_a, member_of_b, church_b):
    response = switch(client, member_of_a, "church-b")

    assert response.status_code == 200
    body = response.json()
    assert body["church"]["slug"] == "church-b"
    assert body["role"] == "pastor"
    assert decode_token(body["access_token"])["church"] == str(church_b.id)


def test_new_token_works(client, member_of_a, member_of_b):
    response = switch(client, member_of_a, "church-b")

    assert response.status_code == 200
    body = response.json()
    new_token = body["access_token"]
    new_headers = {"Authorization": f"Bearer {new_token}"}
    members_response = client.get("/api/members", headers=new_headers)
    assert members_response.status_code == 200
    old_response = client.get("/api/members", headers=auth_headers(member_of_a))
    assert old_response.status_code == 403
    emails = {m["email"] for m in members_response.json()}
    assert emails == {"member@example.com"}


def test_switch_to_church_you_dont_belong_to(client, member_of_a, outsider_in_b):
    response = switch(client, member_of_a, "church-b")

    assert response.status_code == 403
    assert response.json() == {"detail": "You are not a member of this church"}


def test_switch_to_nonexistent_church(client, member_of_a):
    response = switch(client, member_of_a, "nonexistent-church")

    assert response.status_code == 403
    assert response.json() == {"detail": "You are not a member of this church"}


def test_no_token_returns_401(client, member_of_a):
    response = client.post(URL, {"church": "church-b"}, content_type="application/json")

    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}
