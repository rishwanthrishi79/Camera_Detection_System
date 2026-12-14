from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from app.models.camera import Camera, Location, Zone, CameraStream


class CameraRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_cameras(self) -> List[Camera]:
        stmt = select(Camera).options(selectinload(Camera.location))
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def get_camera_by_id(self, camera_id: str) -> Optional[Camera]:
        stmt = select(Camera).options(selectinload(Camera.location)).where(Camera.id == camera_id)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def create_camera(self, name: str, location_id: Optional[str] = None, rtsp_url: Optional[str] = None, fps: float = 30.0) -> Camera:
        camera = Camera(name=name, location_id=location_id, rtsp_url=rtsp_url, fps=fps, status="OFFLINE")
        self.db.add(camera)
        await self.db.flush()
        return camera

    async def update_camera_status(self, camera_id: str, status: str) -> Optional[Camera]:
        camera = await self.get_camera_by_id(camera_id)
        if camera:
            camera.status = status
            await self.db.flush()
        return camera

    async def get_all_locations(self) -> List[Location]:
        stmt = select(Location).options(selectinload(Location.zones))
        result = await self.db.execute(stmt)
        return result.scalars().all()

    async def create_location(self, name: str, address: Optional[str] = None, lat: Optional[float] = None, lng: Optional[float] = None) -> Location:
        loc = Location(name=name, address=address, latitude=lat, longitude=lng)
        self.db.add(loc)
        await self.db.flush()
        return loc

    async def create_zone(self, location_id: str, name: str, zone_type: str, polygon_coords: List) -> Zone:
        zone = Zone(location_id=location_id, name=name, zone_type=zone_type, polygon_coordinates=polygon_coords)
        self.db.add(zone)
        await self.db.flush()
        return zone
