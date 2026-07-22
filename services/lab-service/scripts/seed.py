import asyncio
import os
import sys

# Ensure src/ is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../src")))

from lab_service.config import get_settings
from lab_service.infra.db.models import LabCenterORM
from lab_service.infra.db.session import build_engine, build_session_factory
from sqlalchemy import select

async def main():
    settings = get_settings()
    print(f"Connecting to database: {settings.database_url}")
    engine = build_engine(settings.database_url)
    session_factory = build_session_factory(engine)
    
    centers = [
        LabCenterORM(name="Apollo Diagnostics", city="Bengaluru", home_collection_available=True),
        LabCenterORM(name="Dr. Lal PathLabs", city="Bengaluru", home_collection_available=True),
        LabCenterORM(name="Thyrocare", city="Mumbai", home_collection_available=True),
        LabCenterORM(name="Metropolis Healthcare", city="Delhi", home_collection_available=True),
        LabCenterORM(name="Narayana Health Diagnostics", city="Bengaluru", home_collection_available=False),
        LabCenterORM(name="SRL Diagnostics", city="Mumbai", home_collection_available=True),
    ]
    
    async with session_factory() as session:
        # Check if lab centers table already has records to avoid duplicate seeds
        result = await session.execute(select(LabCenterORM))
        existing_count = len(result.scalars().all())
        if existing_count > 0:
            print("Database already has lab center records. Skipping seeding.")
            await engine.dispose()
            return
        
        print(f"Adding {len(centers)} dummy lab centers...")
        session.add_all(centers)
        await session.commit()
        print("Lab service database seeded successfully!")
        
    await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())
