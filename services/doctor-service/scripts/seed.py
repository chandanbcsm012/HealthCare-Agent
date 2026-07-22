import asyncio
import os
import sys

# Ensure src/ is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from doctor_service.config import get_settings
from doctor_service.infra.db.models import DoctorModel
from doctor_service.infra.db.session import build_engine, build_session_factory
from sqlalchemy import select

async def main():
    settings = get_settings()
    print(f"Connecting to database: {settings.database_url}")
    engine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)
    
    doctors = [
        DoctorModel(name="Dr. Aditi Sharma", specialty="Cardiology", gender="Female", rating=4.8, city="Bengaluru"),
        DoctorModel(name="Dr. Rohan Mehta", specialty="Pediatrics", gender="Male", rating=4.9, city="Bengaluru"),
        DoctorModel(name="Dr. Vikram Malhotra", specialty="Dermatology", gender="Male", rating=4.5, city="Mumbai"),
        DoctorModel(name="Dr. Priya Nair", specialty="General Medicine", gender="Female", rating=4.7, city="Bengaluru"),
        DoctorModel(name="Dr. Rajesh Gupta", specialty="Cardiology", gender="Male", rating=4.2, city="Delhi"),
        DoctorModel(name="Dr. Shalini Sen", specialty="Pediatrics", gender="Female", rating=4.6, city="Mumbai"),
    ]
    
    async with session_factory() as session:
        # Check if doctors table already has records to avoid duplicate seeds
        result = await session.execute(select(DoctorModel))
        existing_count = len(result.scalars().all())
        if existing_count > 0:
            print("Database already has doctor records. Skipping seeding.")
            await engine.dispose()
            return
        
        print(f"Adding {len(doctors)} dummy doctors...")
        session.add_all(doctors)
        await session.commit()
        print("Doctor database seeded successfully!")
        
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())
