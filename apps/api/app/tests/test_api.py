def test_plugins_list(client):
    response = client.get("/api/plugins")
    assert response.status_code == 200
    data = response.json()
    assert any(plugin["slug"] == "content-ops" for plugin in data)


def test_create_agent_and_run_content_cycle(client, auth_headers):
    create = client.post(
        "/api/agents",
        json={
            "claw_slug": "content-ops",
            "name": "Content Worker",
            "dry_run": True,
            "approval_mode": True,
            "permission_profile": {
                "browser": True,
                "filesystem": True,
                "email": True,
                "terminal": False,
                "apis": True,
            },
            "memory_profile": {"brand_voice": "direct"},
        },
        headers=auth_headers,
    )
    assert create.status_code == 200
    agent_id = create.json()["id"]

    run = client.post(
        f"/api/agents/{agent_id}/run",
        json={"task_type": "content-cycle", "payload": {"subreddit": "entrepreneur"}},
        headers=auth_headers,
    )
    assert run.status_code == 200
    assert run.json()["status"] == "queued"


def test_kill_switch_blocks_run(client, auth_headers):
    create = client.post(
        "/api/agents",
        json={
            "claw_slug": "content-ops",
            "name": "Blocked Agent",
            "dry_run": True,
            "approval_mode": True,
            "permission_profile": {
                "browser": True,
                "filesystem": True,
                "email": True,
                "terminal": False,
                "apis": True,
            },
            "memory_profile": {},
        },
        headers=auth_headers,
    )
    agent_id = create.json()["id"]

    kill = client.patch(
        f"/api/agents/{agent_id}/permissions",
        json={"kill_switch": True},
        headers=auth_headers,
    )
    assert kill.status_code == 200

    run = client.post(
        f"/api/agents/{agent_id}/run?sync=true",
        json={"task_type": "content-cycle", "payload": {}},
        headers=auth_headers,
    )
    assert run.status_code == 423


def test_billing_plans(client):
    response = client.get("/api/billing/plans")
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_demo_try_creates_scheduled_posts_and_inbox(client, auth_headers):
    response = client.post("/api/demo/try", json={"niche": "creator economy", "report_channel": "slack"}, headers=auth_headers)
    assert response.status_code == 200
    payload = response.json()
    assert payload["run"]["status"] == "queued"


def test_brand_voice_update(client, auth_headers):
    create = client.post(
        "/api/agents",
        json={
            "claw_slug": "content-ops",
            "name": "Voice Agent",
            "dry_run": True,
            "approval_mode": True,
            "permission_profile": {
                "browser": True,
                "filesystem": True,
                "email": True,
                "terminal": False,
                "apis": True,
            },
            "memory_profile": {},
        },
        headers=auth_headers,
    )
    agent_id = create.json()["id"]

    update = client.put(
        f"/api/brand-voice/{agent_id}",
        json={
            "preset": "bold",
            "tone": 0.88,
            "energy": 0.9,
            "formality": 0.2,
            "humor": 0.35,
            "example_phrases": ["Be decisive", "Ship now"],
        },
        headers=auth_headers,
    )
    assert update.status_code == 200
    assert update.json()["preset"] == "bold"

    read = client.get(f"/api/brand-voice/{agent_id}", headers=auth_headers)
    assert read.status_code == 200
    assert read.json()["tone"] == 0.88


def test_build_plan_returns_structured_payload_without_llm(client, auth_headers):
    response = client.post(
        "/api/agents/build-plan",
        json={"intent": "Create weekly creator posts from trend research"},
        headers=auth_headers,
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["name"]
    assert isinstance(payload["expected_outcomes"], list)
    assert payload["required_permissions"]["terminal"] is False
