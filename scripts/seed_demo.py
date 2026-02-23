#!/usr/bin/env python3
"""Seed a polished Content Ops demo run."""

from __future__ import annotations

import json
import os

import httpx

API = os.getenv("CC_API_URL", "http://localhost:8000")
HEADERS = {"X-User-Id": os.getenv("CC_USER_ID", "demo-founder")}


def main() -> None:
    with httpx.Client(timeout=25.0) as client:
        demo = client.post(
            f"{API}/api/demo/try",
            headers=HEADERS,
            json={"niche": "creator economy", "report_channel": "slack"},
        )
        demo.raise_for_status()
        payload = demo.json()

        agent_id = payload["agent"]["id"]
        scheduled = client.get(f"{API}/api/scheduled-posts/{agent_id}", headers=HEADERS)
        scheduled.raise_for_status()
        inbox = client.get(f"{API}/api/inbox/{agent_id}", headers=HEADERS)
        inbox.raise_for_status()

    print("Demo seed complete")
    print(
        json.dumps(
            {
                "demo": payload,
                "scheduled_posts": scheduled.json()[:5],
                "inbox": inbox.json()[:3],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
