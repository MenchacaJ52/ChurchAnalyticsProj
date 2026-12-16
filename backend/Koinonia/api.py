from ninja import NinjaAPI

from accounts.api import router as auth_router
from accounts.auth import JWTAuth
from attendance.api import router as attendance_router
from churches.api import router as churches_router

api = NinjaAPI(title="Koinonia API", version="0.1.0", auth=JWTAuth())

api.add_router("/auth/", auth_router)
api.add_router("/", churches_router)
api.add_router("/", attendance_router)


@api.get("/health", auth=None, tags=["meta"])
def health(request):
    return {"status": "ok"}
