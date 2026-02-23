from fastapi import APIRouter

router = APIRouter(prefix="/api/setup", tags=["setup"])


@router.get("/wizard")
def wizard_definition() -> dict:
    return {
        "steps": [
            {
                "id": "choose_claw",
                "title": "Choose your Claw",
                "description": "Select the digital employee that matches your workflow",
            },
            {
                "id": "connect_accounts",
                "title": "Connect accounts",
                "description": "Authorize integrations with least-privilege scopes",
            },
            {
                "id": "configure_profile",
                "title": "Configure brand voice/goals",
                "description": "Set voice, KPIs, and default schedules",
            },
            {
                "id": "review_permissions",
                "title": "Review permissions",
                "description": "Enable dry-run/approval modes before activation",
            },
        ]
    }
