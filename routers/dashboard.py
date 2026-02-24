import time
import requests
from fastapi import APIRouter, HTTPException
from concurrent.futures import ThreadPoolExecutor, as_completed

router = APIRouter()
BASE = "https://jsonplaceholder.typicode.com"

def fetch(url):
    try:
        return requests.get(url, timeout=10).json()
    except:
        return None

@router.get("/user-dashboard/{user_id}")
def user_dashboard(user_id: int):
    urls = {
        "profile": f"{BASE}/users/{user_id}",
        "posts":   f"{BASE}/posts?userId={user_id}",
        "albums":  f"{BASE}/albums?userId={user_id}",
        "photos":  f"{BASE}/photos?userId={user_id}&_limit=10",
    }

    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as ex:
        futures = {ex.submit(fetch, url): key for key, url in urls.items()}
        data = {futures[f]: f.result() for f in as_completed(futures)}

    if not data.get("profile"):
        raise HTTPException(404, "User not found")

    return {
        **data,
        "stats": {k: len(v or []) for k, v in data.items() if k != "profile"},
        "time_sec": round(time.perf_counter() - start, 3),
    }