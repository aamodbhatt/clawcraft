"""Background worker entrypoint (reserved for Phase 2 queue workers)."""

from app.core.logging import get_logger

logger = get_logger("clawcraft.worker")


def main() -> None:
    logger.info("worker.startup", message="Worker scaffold active. Configure Redis stream consumers in Phase 2.")


if __name__ == "__main__":
    main()
