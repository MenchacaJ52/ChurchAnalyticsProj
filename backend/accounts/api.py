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
    token = create_token(user, membership.church)
    return Status(
        200,
        {
            "access_token": token,
            "expires_in": settings.JWT_ACCESS_TOKEN_MINUTES * 60,
            "church": membership.church,
            "role": membership.role,
        },
    )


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
