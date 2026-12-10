from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.api.deps import get_current_user
from backend.core.config import get_settings
from backend.core.exceptions import AuthorizationError, ValidationError
from backend.core.security import create_access_token, hash_password, verify_password
from backend.database.models import AuditLogRecord, User, Workspace
from backend.database.session import get_db
from backend.schemas import LoginRequest, RegisterRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _user_dict(u: User) -> dict:
    return {
        "id": u.id,
        "email": u.email,
        "full_name": u.full_name,
        "role": u.role,
        "preferences": u.preferences,
    }


@router.post("/register", response_model=TokenResponse)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email.lower()).first()
    if existing:
        raise ValidationError("An account with this email already exists.")
    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role="researcher",
        preferences={"language": "en", "theme": "dark"},
    )
    db.add(user)
    db.flush()
    db.add(Workspace(name=f"{user.full_name}'s Lab", owner_id=user.id))
    db.add(AuditLogRecord(user_id=user.id, action="register", resource="user", details={"email": user.email}))
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id, {"role": user.role})
    return TokenResponse(access_token=token, user=_user_dict(user))


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise AuthorizationError("Invalid email or password.")
    token = create_access_token(user.id, {"role": user.role})
    db.add(AuditLogRecord(user_id=user.id, action="login", resource="user", details={"email": user.email}))
    db.commit()
    return TokenResponse(access_token=token, user=_user_dict(user))


@router.post("/demo-login", response_model=TokenResponse)
def demo_login(db: Session = Depends(get_db)):
    if get_settings().is_strict_auth:
        raise AuthorizationError("Demo login is disabled in strict/production authentication mode.")
    user = db.query(User).filter(User.email == "scholar@mindtrace.lab").first()
    if not user:
        raise AuthorizationError("Demo user not initialized.")
    token = create_access_token(user.id, {"role": user.role})
    return TokenResponse(access_token=token, user=_user_dict(user))


@router.post("/logout")
def logout():
    return {"status": "logged_out"}


@router.get("/me")
def me(current_user: User = Depends(get_current_user)):
    return _user_dict(current_user)
