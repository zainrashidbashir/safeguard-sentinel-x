"""
============================================================================
3. POSTGRESQL DATABASE CONNECTION & TABLE MODEL (SIMPLE)
============================================================================
Database : PostgreSQL (running locally in WSL2 on 127.0.0.1:5432)
DB Name  : safeguard_sentinel | User: safeguard_user
Real files: backend/app/database.py & backend/app/models.py
"""

from datetime import datetime, timezone
from sqlalchemy import BigInteger, Boolean, DateTime, Float, Integer, String, desc, select
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# 1. Connection String (from .env) using asyncpg driver
DATABASE_URL = "postgresql+asyncpg://safeguard_user:SentinelPostgres2026!@127.0.0.1:5432/safeguard_sentinel"

engine = create_async_engine(DATABASE_URL)
AsyncSessionLocal = async_sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


# 2. Table Definition: "sensor_readings" in PostgreSQL
class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(String(64), nullable=False)
    gas_raw: Mapped[int] = mapped_column(Integer, nullable=False)
    gas_level: Mapped[str] = mapped_column(String(32), nullable=False)
    flame_detected: Mapped[bool] = mapped_column(Boolean, nullable=False)
    temperature: Mapped[float | None] = mapped_column(Float, nullable=True)
    humidity: Mapped[float | None] = mapped_column(Float, nullable=True)
    hazard_status: Mapped[str] = mapped_column(String(32), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


# 3. How Data is INSERTED into PostgreSQL (from MQTT)
async def save_reading(gas_raw: int, flame: bool, temp: float, hum: float) -> None:
    async with AsyncSessionLocal() as db:
        row = SensorReading(
            device_id="device01",
            gas_raw=gas_raw,
            gas_level="WARNING" if gas_raw > 1800 else "NORMAL",
            flame_detected=flame,
            temperature=temp,
            humidity=hum,
            hazard_status="CRITICAL_FLAME" if flame else "SAFE",
        )
        db.add(row)         # Stage INSERT
        await db.commit()   # Write to PostgreSQL on disk


# 4. How Data is READ from PostgreSQL (for API / Dashboard)
async def get_latest_reading() -> SensorReading | None:
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(SensorReading)
            .where(SensorReading.device_id == "device01")
            .order_by(desc(SensorReading.id))
            .limit(1)
        )
        return result.scalar_one_or_none()
