from datetime import datetime

from ninja import Field, Router, Schema

from accounts.auth import require_role
from churches.models import Membership

router = Router(tags=["churches"])


class MemberOut(Schema):
    id: int
    email: str = Field(..., alias="user.email")
    role: str
    created_at: datetime


@router.get("/members", response=list[MemberOut])
def list_members(request):
    require_role(request, Membership.Role.PASTOR)
    return (
        Membership.objects.for_church(request.church).select_related("user").order_by("user__email")
    )
