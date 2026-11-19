from datetime import UTC, datetime, timedelta

import jwt
from django.conf import settings


def create_token(user, church):
    now = datetime.now(UTC)

    payload = {
        "sub": str(user.id),
        "church": str(church.id),
        "iat": now,
        "exp": now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token):
    options = {"require": ["exp", "sub", "church"]}

    try:
        return jwt.decode(
            token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM], options=options
        )
    except jwt.InvalidTokenError:
        return None
