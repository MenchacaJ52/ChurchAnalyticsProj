from django.conf import settings
from django.contrib.auth import authenticate
from ninja import Router, Schema, Status

from accounts.tokens import create_token
from churches.models import Membership

router = Router(tags=["auth"])


class LoginIn(Schema):
    email: str
    password: str
    church: str | None = None


class ChurchOut(Schema):
    id: int
    name: str
    slug: str


class TokenOut(Schema):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    church: ChurchOut
    role: str


class ChooseChurchOut(Schema):
    detail: str
    churches: list[ChurchOut]


class ErrorOut(Schema):
    detail: str


class SwitchChurchIn(Schema):
    church: str


def token_response(membership):
    return {
        "access_token": create_token(membership.user, membership.church),
        "expires_in": settings.JWT_ACCESS_TOKEN_MINUTES * 60,
        "church": membership.church,
        "role": membership.role,
    }


@router.post("/login", auth=None, response={200: TokenOut, 400: ChooseChurchOut, 401: ErrorOut})
def login(request, data: LoginIn):
    user = authenticate(request, email=data.email, password=data.password)
    if user is None:
        return Status(401, {"detail": "Invalid credentials"})
    memberships = Membership.objects.filter(user=user).select_related("church")
    if data.church:
        membership = memberships.filter(church__slug=data.church).first()
        if membership is None:
            return Status(401, {"detail": "Invalid credentials"})
    else:
        count = memberships.count()
        if count == 0:
            return Status(401, {"detail": "Invalid credentials"})
        if count > 1:
            return Status(
                400,
                {
                    "detail": "Choose a church",
                    "churches": [m.church for m in memberships],
                },
            )
        membership = memberships.first()
    return Status(200, token_response(membership))


class MeOut(Schema):
    email: str
    church: ChurchOut
    role: str


@router.get("/me", response=MeOut)
def me(request):
    return {
        "email": request.user.email,
        "church": request.church,
        "role": request.membership.role,
    }


@router.post("/switch-church", response={200: TokenOut, 403: ErrorOut})
def switch_church(request, data: SwitchChurchIn):
    membership = (
        Membership.objects.filter(user=request.user, church__slug=data.church)
        .select_related("church")
        .first()
    )
    if membership is None:
        return Status(403, {"detail": "You are not a member of this church"})
    return Status(200, token_response(membership))
