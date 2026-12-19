from collections.abc import AsyncIterable

import psycopg
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.sse import EventSourceResponse, ServerSentEvent
from starlette.concurrency import run_in_threadpool

from sqlalchemy import select

from app.db import SessionLocal
from app.schemas import ErrorResponse
from app.live import hub, seats_snapshot, viewers
from app.models import Event

router = APIRouter(prefix="/api/live", tags=["Реальное время"])

def load_snapshot() -> list[dict]:
    with SessionLocal() as session:
        return seats_snapshot(session)

@router.get("/seats", response_class=EventSourceResponse, summary="Поток свободных мест")
async def seats_stream() -> AsyncIterable[ServerSentEvent]:
    subscription = hub.subscribe()
    try:
        snapshot = await run_in_threadpool(load_snapshot)
        yield ServerSentEvent(event="snapshot", data=snapshot, retry=3000)
        while not (subscription.dropped and subscription.queue.empty()):
            payload = await subscription.queue.get()
            yield ServerSentEvent(event="seats", raw_data=payload)
    finally:
        hub.unsubscribe(subscription)


def published_event(event_id: int) -> int:
    """Поток зрителей есть только у опубликованных мероприятий.

    Свою короткую сессию открываем и закрываем здесь: поток живёт часами, и держать
    на каждого зрителя соединение с базой нельзя.
    """
    with SessionLocal() as session:
        event_status = session.scalar(select(Event.status).where(Event.id == event_id))
    if event_status != "published":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Мероприятие не найдено")
    return event_id


@router.get(
    "/events/{event_id}/viewers",
    response_class=EventSourceResponse,
    responses={404: {"model": ErrorResponse, "description": "Мероприятия нет или оно не опубликовано"}},
    summary="Сколько человек сейчас смотрят мероприятие",
)
async def viewers_stream(event_id: Annotated[int, Depends(published_event)]) -> AsyncIterable[ServerSentEvent]:
    """При подключении и при отключении любого зрителя все зрители этого мероприятия
    получают событие `viewers` с новым числом. Своё число зритель получает сразу при подключении."""
    subscription = viewers.join(event_id)
    try:
        while not (subscription.dropped and subscription.queue.empty()):
            payload = await subscription.queue.get()
            yield ServerSentEvent(event="viewers", raw_data=payload, retry=3000)
    finally:
        viewers.leave(event_id, subscription)
