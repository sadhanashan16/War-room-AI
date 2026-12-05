from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models import User
from app.schemas.common import ApiResponse, MessageOut, ok
from app.schemas.user import PasswordChange, UserOut, UserUpdate
from app.services.user_service import UserService

router = APIRouter()


@router.get("/me", response_model=ApiResponse[UserOut])
def get_me(user: User = Depends(get_current_user)):
    return ok(UserOut.model_validate(user))


@router.patch("/me", response_model=ApiResponse[UserOut])
def update_me(data: UserUpdate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ok(UserOut.model_validate(UserService(db).update(user, data)))


@router.put("/me/password", response_model=ApiResponse[MessageOut])
def change_password(data: PasswordChange, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    UserService(db).change_password(user, data)
    return ok({"message": "Password updated"})


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_me(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Delete the account and all owned data (cascade)."""
    UserService(db).delete(user)
