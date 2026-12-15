"""Гонка за аудиторию: три запроса одновременно создают мероприятие в одной аудитории
на одно и то же время.

Запуск (API должен работать на localhost:8000):

    docker compose exec api python scripts/race_rooms.py

Пауза между запросами: STAGGER=0.5 python scripts/race_rooms.py (0.5 с между стартами).

Каждый запуск берёт новое окно времени в будущем, поэтому результаты прошлых запусков
не мешают.
"""
import os
import random
import sys
import threading
import time
from collections import Counter
from datetime import datetime, timedelta, timezone

import httpx

BASE = os.environ.get("API_URL", "http://localhost:8000")
TOMSK = timezone(timedelta(hours=7))
WORKERS = 3
STAGGER = float(os.environ.get("STAGGER", "0"))  # пауза между стартами запросов, секунды
ROOM_ID = 2          # Ауд. 101, вмещает 120
CLUB_ID = 1          # IT-клуб (у клуба есть организатор)


def main() -> None:
    # случайное окно в 2030-м году: два запуска подряд не пересекаются
    day = datetime(2030, 1, 1, 8, tzinfo=TOMSK) + timedelta(days=random.randrange(3000))
    starts, ends = day, day + timedelta(hours=2)

    barrier = threading.Barrier(WORKERS)  # все запросы стартуют одновременно
    results: list[tuple[int, str]] = []
    lock = threading.Lock()

    def worker(n: int) -> None:
        body = {
            "title": f"Гонка {n}",
            "club_id": CLUB_ID,
            "room_id": ROOM_ID,
            "starts_at": starts.isoformat(),
            "ends_at": ends.isoformat(),
            "capacity": 20,
        }
        with httpx.Client(base_url=BASE, timeout=10) as client:
            barrier.wait()
            time.sleep(n * STAGGER)  # 0 — все запросы одновременно
            response = client.post("/api/events", json=body)
        detail = response.json().get("detail", "") if response.status_code >= 400 else "создано"
        with lock:
            results.append((response.status_code, str(detail)))

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(WORKERS)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    print(f"Окно: {starts:%d.%m.%Y %H:%M}–{ends:%H:%M}")
    for code, detail in sorted(results):
        # название занятого мероприятия и время в тексте отличаются, сравниваем по началу
        print(f"  {code}  {detail}")
    print("Коды:", dict(Counter(code for code, _ in results)))
    sys.exit(0 if Counter(c for c, _ in results)[201] == 1 else 1)


if __name__ == "__main__":
    main()
