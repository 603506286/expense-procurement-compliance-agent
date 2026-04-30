from app.db.database import init_db, seed_db


def main() -> None:
    init_db()
    seed_db()
    print("Seeded compliance_agent.db")


if __name__ == "__main__":
    main()
