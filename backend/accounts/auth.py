from ninja.errors import HttpError
from ninja.security import HttpBearer

from accounts.tokens import decode_token
from churches.models import Membership


class JWTAuth(HttpBearer):
    def authenticate(self, request, token):
        claims = decode_token(token)
        if claims is None:
            return None  # bad/expired token → Ninja sends 401

        membership = (
            Membership.objects.filter(
                user_id=claims["sub"],
                church_id=claims["church"],
                user__is_active=True,
            )
            .select_related("user", "church")
            .first()
        )

        if membership is None:
            return None

        request.user = membership.user
        request.church = membership.church
        request.membership = membership
        return membership


def require_role(request, *roles):
    if request.membership.role not in roles:
        raise HttpError(403, "You do not have permission to access this resource.")
