import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.security import get_password_hash
from app.models.user import Role, User
from app.models.camera import Location, Camera
from app.models.ai import Model

logger = logging.getLogger("smartcity.seed")


async def seed_initial_data(db: AsyncSession):
    """Seed baseline system roles, admin account, locations, and AI models."""
    # 1. Seed Roles
    roles_data = [
        {"name": "SUPER_ADMIN", "description": "Full system administrator access", "permissions": ["*"]},
        {"name": "ADMIN", "description": "Administrative access to settings, cameras, and users", "permissions": ["read", "write", "manage_cameras", "manage_users"]},
        {"name": "SECURITY_OPERATOR", "description": "Command Center Operator monitoring feeds and managing alerts", "permissions": ["read", "acknowledge_alerts", "manage_incidents"]},
        {"name": "ANALYST", "description": "Data analyst for business safety metrics and MLOps experiments", "permissions": ["read", "analytics", "experiments"]},
        {"name": "VIEWER", "description": "Read-only dashboard view", "permissions": ["read"]}
    ]

    for role_info in roles_data:
        stmt = select(Role).where(Role.name == role_info["name"])
        res = await db.execute(stmt)
        if not res.scalars().first():
            db.add(Role(name=role_info["name"], description=role_info["description"], permissions=role_info["permissions"]))
    
    await db.flush()

    # 2. Seed Admin User
    admin_role_stmt = select(Role).where(Role.name == "SUPER_ADMIN")
    admin_role = (await db.execute(admin_role_stmt)).scalars().first()

    stmt = select(User).where(User.email == "admin@smartcity.gov")
    admin_user = (await db.execute(stmt)).scalars().first()

    if not admin_user and admin_role:
        db.add(User(
            email="admin@smartcity.gov",
            password_hash=get_password_hash("Admin@123456"),
            full_name="System Super Administrator",
            role_id=admin_role.id,
            is_active=True
        ))
        logger.info("Created default administrator: admin@smartcity.gov / Admin@123456")

    # 3. Seed Sample Location & Camera
    loc_stmt = select(Location).where(Location.name == "Downtown Central Square")
    loc = (await db.execute(loc_stmt)).scalars().first()
    if not loc:
        loc = Location(
            name="Downtown Central Square",
            address="100 Main Street, Metropolitan District",
            latitude=37.7749,
            longitude=-122.4194,
            risk_level="MEDIUM"
        )
        db.add(loc)
        await db.flush()

    cam_stmt = select(Camera).where(Camera.name == "Camera 01 - North Entrance")
    cam = (await db.execute(cam_stmt)).scalars().first()
    if not cam:
        db.add(Camera(
            name="Camera 01 - North Entrance",
            location_id=loc.id,
            rtsp_url="storage/video_clips/sample_surveillance.mp4",
            resolution="1920x1080",
            fps=30.0,
            status="ONLINE",
            latitude=37.7751,
            longitude=-122.4192
        ))
        db.add(Camera(
            name="Camera 02 - East Plaza Crowd Feed",
            location_id=loc.id,
            rtsp_url="storage/video_clips/crowd_sample.mp4",
            resolution="1920x1080",
            fps=30.0,
            status="ONLINE",
            latitude=37.7748,
            longitude=-122.4196
        ))

    # 4. Seed Baseline AI Fusion Model Metadata
    model_stmt = select(Model).where(Model.name == "MultiBackbone-AttentionFusion-v1")
    model = (await db.execute(model_stmt)).scalars().first()
    if not model:
        db.add(Model(
            name="MultiBackbone-AttentionFusion-v1",
            architecture="CNN_VIT_TEMPORAL_FUSION",
            version="1.0.0",
            backbones_used=["ResNet50", "Swin-T", "R2Plus1D"],
            fusion_strategy="ATTENTION",
            weights_path="storage/models/fusion_model_v1.pth",
            is_active=True
        ))

    await db.commit()
    logger.info("Initial seed data applied successfully.")
