import argparse

from app.database import SessionLocal
from app.models import Role, User
from app.security import hash_password


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a dispatcher account")
    parser.add_argument("email")
    parser.add_argument("password")
    args = parser.parse_args()

    with SessionLocal() as db:
        db.add(
            User(
                email=args.email,
                hashed_password=hash_password(args.password),
                role=Role.DISPATCHER,
            )
        )
        db.commit()
    print(f"Created dispatcher {args.email}")


if __name__ == "__main__":
    main()