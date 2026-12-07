"""Calls to the other services over REST/HTTP.

In Docker Compose and Kubernetes the services find each other by name
(for example http://user-service:8000), using Docker or Kubernetes DNS.
"""
import os

import httpx
from fastapi import HTTPException, status

USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://user-service:8000")
RESTAURANT_SERVICE_URL = os.getenv("RESTAURANT_SERVICE_URL", "http://restaurant-service:8000")
TIMEOUT = float(os.getenv("SERVICE_TIMEOUT_SECONDS", "5"))
INTERNAL_SERVICE_TOKEN = os.getenv("INTERNAL_SERVICE_TOKEN")

def check_user(user_id: int) -> None:
    """Ask the User Service whether the customer exists."""
    if not INTERNAL_SERVICE_TOKEN:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Internal service authentication is not configured",
        )

    try:
        r = httpx.get(
            f"{USER_SERVICE_URL}/users/{user_id}",
            headers={"X-Internal-Service-Token": INTERNAL_SERVICE_TOKEN},
            timeout=TIMEOUT,
        )
    except httpx.HTTPError:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "User Service is unavailable",
        )

    if r.status_code == 404:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    if r.status_code != 200:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "User Service returned an error")


def get_quote(restaurant_id: str, items: list[dict]) -> dict:
    """Ask the Restaurant Service to price the order (checks open + dishes available)."""
    try:
        r = httpx.post(
            f"{RESTAURANT_SERVICE_URL}/restaurants/{restaurant_id}/quote",
            json={"items": items},
            timeout=TIMEOUT,
        )
    except httpx.HTTPError:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Restaurant Service is unavailable")
    if r.status_code in (400, 404, 409):
        # Pass the Restaurant Service's reason straight to the customer (closed, sold out, ...).
        raise HTTPException(r.status_code, r.json().get("detail", "Order could not be priced"))
    if r.status_code != 200:
        raise HTTPException(status.HTTP_502_BAD_GATEWAY, "Restaurant Service returned an error")
    return r.json()
