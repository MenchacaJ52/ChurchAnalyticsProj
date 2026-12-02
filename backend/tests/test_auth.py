from accounts.tokens import create_token

ME = "/api/auth/me"


def get_me(client, token=None):
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    return client.get(ME, headers=headers)


def test_valid_token_returns_user_info(client, member_of_a):
    token = create_token(member_of_a.user, member_of_a.church)
    response = get_me(client, token)

    assert response.status_code == 200
    body = response.json()
    assert body["email"] == member_of_a.user.email
    assert body["church"]["slug"] == "church-a"
    assert body["role"] == "volunteer"


def test_no_token_returns_401(client, member_of_a):
    response = get_me(client)

    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_garbage_token_returns_401(client, member_of_a):
    response = get_me(client, token="garbage")

    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_wrong_church_token_returns_401(client, member_of_a, church_b):
    token = create_token(member_of_a.user, church_b)
    response = get_me(client, token)

    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_membership_deleted_after_login_returns_401(client, member_of_a):
    token = create_token(member_of_a.user, member_of_a.church)
    member_of_a.delete()
    response = get_me(client, token)

    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_deactivated_user_after_login_returns_401(client, member_of_a):
    token = create_token(member_of_a.user, member_of_a.church)
    member_of_a.user.is_active = False
    member_of_a.user.save()
    response = get_me(client, token)

    assert response.status_code == 401
    assert response.json() == {"detail": "Unauthorized"}


def test_token_church_decides_which_church_you_see(
    client, user, member_of_a, member_of_b, church_b
):
    token = create_token(user, church_b)

    response = get_me(client, token)

    assert response.status_code == 200
    body = response.json()
    assert body["church"]["slug"] == "church-b"
    assert body["role"] == "pastor"


def test_health_endpoint_is_public(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
