from fastapi import APIRouter, HTTPException, status

from app import storage
from app.schemas import Club, ClubCreate, ErrorResponse, Room

router = APIRouter(prefix="/api", tags=["Справочники"])

NAME_TAKEN = {409: {"model": ErrorResponse, "description": "Клуб с таким названием уже есть"}}
CLUB_NOT_FOUND = {404: {"model": ErrorResponse, "description": "Клуб не найден"}}


def check_name_free(name: str, club_id: int | None = None) -> None:
    """Название клуба уникально без учёта регистра."""
    for club in storage.CLUBS.values():
        if club["id"] != club_id and club["name"].casefold() == name.casefold():
            raise HTTPException(status.HTTP_409_CONFLICT, f"Клуб «{club['name']}» уже есть")


@router.get("/clubs", response_model=list[Club], summary="Клубы")
def list_clubs():
    return list(storage.CLUBS.values())


@router.get(
    "/clubs/{club_id}",
    response_model=Club,
    responses={404: {"model": ErrorResponse, "description": "Клуб не найден"}},
    summary="Один клуб",
)
def get_club(club_id: int):
    club = storage.CLUBS.get(club_id)
    if club is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")
    return club


@router.get("/rooms", response_model=list[Room], summary="Аудитории")
def list_rooms():
    return list(storage.ROOMS.values())


@router.post(
    "/clubs",
    response_model=Club,
    status_code=status.HTTP_201_CREATED,
    responses=NAME_TAKEN,
    summary="Создать клуб",
)
def create_club(payload: ClubCreate):
    """Название от 2 до 100 символов, пробелы по краям обрезаются, повтор без учёта регистра — 409."""
    check_name_free(payload.name)
    club = {"id": storage.next_club_id(), "name": payload.name}
    storage.CLUBS[club["id"]] = club
    return club


@router.patch(
    "/clubs/{club_id}",
    response_model=Club,
    responses={**CLUB_NOT_FOUND, **NAME_TAKEN},
    summary="Переименовать клуб",
)
def rename_club(club_id: int, payload: ClubCreate):
    """Меняет название клуба. Тот же клуб можно «переименовать» в его же название (например, сменить регистр)."""
    club = storage.CLUBS.get(club_id)
    if club is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")
    check_name_free(payload.name, club_id=club_id)
    club["name"] = payload.name
    return club


@router.delete(
    "/clubs/{club_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        **CLUB_NOT_FOUND,
        409: {"model": ErrorResponse, "description": "У клуба есть мероприятия"},
    },
    summary="Удалить клуб",
)
def delete_club(club_id: int):
    """Клуб, у которого есть мероприятия, удалить нельзя."""
    if club_id not in storage.CLUBS:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Клуб не найден")
    count = sum(1 for e in storage.EVENTS.values() if e["club_id"] == club_id)
    if count:
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"Нельзя удалить клуб: у него мероприятий — {count}"
        )
    del storage.CLUBS[club_id]
