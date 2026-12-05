from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, ok
from app.schemas.user import TokenOut, UserCreate, UserLogin, UserOut
from app.services.user_service import AuthService

router = APIRouter()


@router.post("/register", response_model=ApiResponse[TokenOut], status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)):
    """Create an account and return a JWT access token."""
    svc = AuthService(db)
    user = svc.register(data)
    return ok({**svc.token_for(user), "user": UserOut.model_validate(user)})


@router.post("/login", response_model=ApiResponse[TokenOut])
def login(data: UserLogin, db: Session = Depends(get_db)):
    """Login with username (or email) + password."""
    svc = AuthService(db)
    user = svc.authenticate(data.username, data.password)
    return ok({**svc.token_for(user), "user": UserOut.model_validate(user)})


@router.get("/me", response_model=ApiResponse[UserOut])
def me(user: User = Depends(get_current_user)):
    return ok(UserOut.model_validate(user))


@router.post("/refresh", response_model=ApiResponse[TokenOut])
def refresh(user: User = Depends(get_current_user)):
    """Issue a fresh token for a still-valid token."""
    return ok({**AuthService.token_for(user), "user": UserOut.model_validate(user)})
