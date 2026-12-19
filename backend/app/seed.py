"""Create demo data so a fresh install has something to look at.

Runs only when SEED_DEMO_DATA=true, and only when there are no users yet.
These credentials are for local demos only.
"""

import os

from sqlalchemy import select

from app.database import SessionLocal
from app.models import Customer, Driver, Job, Role, User, Vehicle
from app.security import hash_password

DEMO_PASSWORD = "demo-password-123"


def seed() -> None:
    if os.environ.get("SEED_DEMO_DATA", "").lower() != "true":
        print("SEED_DEMO_DATA is not 'true'; skipping demo data.")
        return

    with SessionLocal() as db:
        if db.scalar(select(User.id).limit(1)) is not None:
            print("Users already exist; skipping demo data.")
            return

        customers = [
            Customer(name="Acme Logistics", email="ops@acme.example"),
            Customer(name="Harbor Freight Co.", email="dispatch@harbor.example"),
        ]
        drivers = [
            Driver(name="Sam Rivera", phone="555-0100"),
            Driver(name="Kim Lee", phone="555-0101"),
            Driver(name="Alex Morgan", phone="555-0102"),
        ]
        vehicles = [
            Vehicle(plate="TRK-101", description="Box truck", capacity_kg=4000),
            Vehicle(plate="TRK-102", description="Flatbed", capacity_kg=8000),
        ]
        db.add_all(customers + drivers + vehicles)
        db.flush()  # assigns database IDs so we can link records below

        db.add_all(
            [
                User(
                    email="dispatcher@demo.dev",
                    hashed_password=hash_password(DEMO_PASSWORD),
                    role=Role.DISPATCHER,
                ),
                User(
                    email="sam@demo.dev",
                    hashed_password=hash_password(DEMO_PASSWORD),
                    role=Role.DRIVER,
                    driver_id=drivers[0].id,
                ),
            ]
        )
        db.add_all(
            [
                Job(
                    customer_id=customers[0].id,
                    pickup_address="120 Industrial Way",
                    dropoff_address="48 Harbor Rd",
                ),
                Job(
                    customer_id=customers[1].id,
                    pickup_address="5 Dockside Ave",
                    dropoff_address="900 Commerce St",
                ),
                Job(
                    customer_id=customers[0].id,
                    pickup_address="77 Mill Lane",
                    dropoff_address="310 Depot St",
                    notes="Call on arrival",
                ),
            ]
        )
        db.commit()
        print(f"Demo data created. Logins: dispatcher@demo.dev, sam@demo.dev / {DEMO_PASSWORD}")


if __name__ == "__main__":
    seed()