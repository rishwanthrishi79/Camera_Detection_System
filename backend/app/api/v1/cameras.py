from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.repositories.camera_repository import CameraRepository
from app.schemas.camera import CameraResponse, CameraCreate, CameraUpdate, LocationResponse, LocationBase, ZoneResponse, ZoneCreate
from app.api.deps import get_current_user, RoleChecker
from app.models.user import User

router = APIRouter(prefix="/cameras", tags=["Cameras & Locations"])


@router.get("", response_model=List[CameraResponse])
async def list_cameras(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Retrieve all CCTV cameras."""
    repo = CameraRepository(db)
    cameras = await repo.get_all_cameras()
    return [CameraResponse.model_validate(c) for c in cameras]


@router.post("", response_model=CameraResponse, dependencies=[Depends(RoleChecker(["ADMIN", "SUPER_ADMIN"]))])
async def create_camera(
    cam_in: CameraCreate,
    db: AsyncSession = Depends(get_db)
):
    """Register a new camera feed."""
    repo = CameraRepository(db)
    cam = await repo.create_camera(
        name=cam_in.name,
        location_id=cam_in.location_id,
        rtsp_url=cam_in.rtsp_url,
        fps=cam_in.fps
    )
    return CameraResponse.model_validate(cam)


@router.get("/locations", response_model=List[LocationResponse])
async def list_locations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """List monitored city locations."""
    repo = CameraRepository(db)
    locations = await repo.get_all_locations()
    return [LocationResponse.model_validate(l) for l in locations]


@router.post("/locations", response_model=LocationResponse, dependencies=[Depends(RoleChecker(["ADMIN", "SUPER_ADMIN"]))])
async def create_location(
    loc_in: LocationBase,
    db: AsyncSession = Depends(get_db)
):
    """Create a new smart city monitoring location."""
    repo = CameraRepository(db)
    loc = await repo.create_location(
        name=loc_in.name,
        address=loc_in.address,
        lat=loc_in.latitude,
        lng=loc_in.longitude
    )
    return LocationResponse.model_validate(loc)


@router.post("/zones", response_model=ZoneResponse, dependencies=[Depends(RoleChecker(["ADMIN", "SUPER_ADMIN"]))])
async def create_restricted_zone(
    zone_in: ZoneCreate,
    db: AsyncSession = Depends(get_db)
):
    """Define a polygon zone for loitering/intrusion monitoring."""
    repo = CameraRepository(db)
    zone = await repo.create_zone(
        location_id=zone_in.location_id,
        name=zone_in.name,
        zone_type=zone_in.zone_type,
        polygon_coords=zone_in.polygon_coordinates
    )
    return ZoneResponse.model_validate(zone)
