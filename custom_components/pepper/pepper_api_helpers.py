"""Headers, exception types, and parsing helpers for the Pepper API client."""

from __future__ import annotations

import random
from typing import Any

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/119.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0",
]


def get_random_headers() -> dict[str, str]:
    """Generate random browser-like headers to mimic a real user session."""
    ua = random.choice(USER_AGENTS)
    headers = {
        "User-Agent": ua,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
        "Accept-Language": "de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
    }

    if "Chrome" in ua:
        headers["Sec-CH-UA"] = (
            '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"'
        )
        headers["Sec-CH-UA-Mobile"] = "?0"
        headers["Sec-CH-UA-Platform"] = '"Windows"' if "Windows" in ua else '"macOS"'

    return headers


class PepperAuthError(Exception):
    """Exception raised when authentication fails."""


def parse_pepper_threads(
    threads: list[dict[str, Any]], image_host: str, is_freebies: bool = False
) -> list[dict[str, Any]]:
    """Normalize raw Pepper GraphQL thread objects into deal dicts."""
    deals = []
    for t in threads:
        image_url = None
        main_img = t.get("mainImage")
        if main_img and main_img.get("path") and main_img.get("name"):
            path = main_img["path"]
            name = main_img["name"]
            image_url = f"{image_host}/{path}/{name}/re/300x300/qt/60/{name}.jpg"

        merchant = t.get("merchant") or {}
        user = t.get("user") or {}

        group_list = []
        for g in t.get("groups") or []:
            for gp in g.get("groupsPath") or []:
                url = gp.get("pageUrl")
                if url:
                    slug = url.rstrip("/").split("/")[-1]
                    if slug:
                        prettified_name = slug.replace("-", " ").title()
                        if prettified_name not in group_list:
                            group_list.append(prettified_name)

        deals.append(
            {
                "id": t.get("threadId"),
                "title": t.get("title"),
                "url": t.get("url"),
                "price": t.get("price"),
                "next_best_price": t.get("nextBestPrice"),
                "temperature": t.get("temperature"),
                "published_at": t.get("publishedAt"),
                "created_at": t.get("createdAt"),
                "picked_at": t.get("pickedAt"),
                "description": t.get("description"),
                "voucher_code": t.get("voucherCode"),
                "type": t.get("type"),
                "status": t.get("status"),
                "is_expired": t.get("isExpired"),
                "expirable": t.get("expirable"),
                "comment_count": t.get("commentCount"),
                "share_count": t.get("shareCount"),
                "merchant": merchant.get("merchantName"),
                "merchant_id": merchant.get("merchantId"),
                "merchant_page_url": merchant.get("merchantPageUrl"),
                "merchant_url_name": merchant.get("merchantUrlName"),
                "submitter_id": user.get("userId"),
                "submitter": user.get("username"),
                "image_url": image_url,
                "groups": group_list,
            }
        )

    if is_freebies:
        return [
            d
            for d in deals
            if d.get("price") == 0
            or d.get("price") == 0.0
            or d.get("type") == "Freebie"
        ]

    return deals
