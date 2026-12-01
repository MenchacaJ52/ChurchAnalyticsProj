import pytest

from accounts.models import User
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
