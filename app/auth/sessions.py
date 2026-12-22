import json
import secrets

from fastapi import HTTPException, Request
from redis.asyncio import Redis
from redis.exceptions import RedisError

from core.config import REDIS_URL, SESSION_TTL


redis_client = Redis.from_url(
    REDIS_URL,
    decode_responses=True,
    socket_connect_timeout=3,
    socket_timeout=3,
)

SESSION_PREFIX = "session:"


def session_key(session_id: str) -> str:
    return f"{SESSION_PREFIX}{session_id}"


async def create_session(
    request: Request,
    user: dict,
    id_token: str,
) -> None:

    old_session_id = request.session.get("session_id")

    session_id = secrets.token_urlsafe(32)

    session_data = {
        "user": user,
        "id_token": id_token,
    }

    try:
        async with redis_client.pipeline(
            transaction=True
        ) as pipeline:

            if old_session_id:
                pipeline.delete(
                    session_key(old_session_id)
                )

            pipeline.setex(
                session_key(session_id),
                SESSION_TTL,
                json.dumps(session_data),
            )

            await pipeline.execute()

    except RedisError as exc:
        raise HTTPException(
            status_code=503,
            detail="Session service unavailable",
        ) from exc

    request.session.clear()
    request.session["session_id"] = session_id


async def get_session(request: Request) -> dict | None:

    session_id = request.session.get("session_id")

    if not session_id:
        return None

    try:
        data = await redis_client.get(
            session_key(session_id)
        )

    except RedisError as exc:
        raise HTTPException(
            status_code=503,
            detail="Session service unavailable",
        ) from exc

    if data is None:
        request.session.clear()
        return None

    try:
        session = json.loads(data)

        if (
            not isinstance(session, dict)
            or not isinstance(session.get("user"), dict)
            or not session["user"].get("id")
        ):
            raise ValueError("Invalid session")

    except (ValueError, TypeError):
        request.session.clear()
        return None

    return session


async def delete_session(request: Request) -> dict | None:

    session_id = request.session.get("session_id")

    data = None

    if session_id:
        try:
            data = await redis_client.getdel(
                session_key(session_id)
            )

        except RedisError as exc:
            raise HTTPException(
                status_code=503,
                detail="Session service unavailable",
            ) from exc

    request.session.clear()

    if data is None:
        return None

    try:
        session = json.loads(data)
        return session if isinstance(session, dict) else None

    except (ValueError, TypeError):
        return None


async def close_redis() -> None:
    await redis_client.aclose()
