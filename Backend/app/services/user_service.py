"""User registration/authentication and player profile services."""
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.exceptions import AuthError, ConflictError, NotFoundError
from app.core.security import burn_password_check, create_access_token, hash_password, verify_password
from app.models import PlayerPreference, PlayerProfile, User
from app.schemas.user import (
    PasswordChange,
    PlayerPreferenceIn,
    PlayerProfileCreate,
    PlayerProfileUpdate,
    UserCreate,
    UserUpdate,
)


class AuthService:
    def __init__(self, db: Session):
        self.db = db

    def register(self, data: UserCreate) -> User:
        exists = self.db.scalar(
            select(User).where(or_(User.email == data.email.lower(), User.username == data.username))
        )
        if exists:
            raise ConflictError("Email or username already registered")
        user = User(
            email=data.email.lower(), username=data.username,
            hashed_password=hash_password(data.password), full_name=data.full_name,
        )
        self.db.add(user)
        self.db.flush()
        return user

    def authenticate(self, username: str, password: str) -> User:
        user = self.db.scalar(
            select(User).where(or_(User.username == username, User.email == username.lower()))
        )
        if user is None:
            burn_password_check(password)
            raise AuthError("Incorrect username or password")
        if not verify_password(password, user.hashed_password):
            raise AuthError("Incorrect username or password")
        if not user.is_active:
            raise AuthError("User is inactive")
        return user

    @staticmethod
    def token_for(user: User) -> dict:
        return {
            "access_token": create_access_token(user.id),
            "token_type": "bearer",
            "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        }


class UserService:
    def __init__(self, db: Session):
        self.db = db

    def update(self, user: User, data: UserUpdate) -> User:
        payload = data.model_dump(exclude_unset=True)
        if "email" in payload and payload["email"]:
            payload["email"] = payload["email"].lower()
            other = self.db.scalar(select(User).where(User.email == payload["email"], User.id != user.id))
            if other:
                raise ConflictError("Email already in use")
        for k, v in payload.items():
            setattr(user, k, v)
        self.db.flush()
        return user

    def change_password(self, user: User, data: PasswordChange) -> None:
        if not verify_password(data.current_password, user.hashed_password):
            raise AuthError("Current password is incorrect")
        user.hashed_password = hash_password(data.new_password)
        self.db.flush()

    def delete(self, user: User) -> None:
        self.db.delete(user)
        self.db.flush()


class PlayerService:
    def __init__(self, db: Session):
        self.db = db

    def get(self, user: User) -> PlayerProfile:
        profile = self.db.scalar(select(PlayerProfile).where(PlayerProfile.user_id == user.id))
        if not profile:
            raise NotFoundError("Player profile not found; create one first")
        return profile

    def get_optional(self, user_id: int) -> PlayerProfile | None:
        return self.db.scalar(select(PlayerProfile).where(PlayerProfile.user_id == user_id))

    def create(self, user: User, data: PlayerProfileCreate, data_source: str = "manual") -> PlayerProfile:
        if self.get_optional(user.id):
            raise ConflictError("Player profile already exists; use PUT/PATCH to update")
        payload = data.model_dump()
        profile = PlayerProfile(user_id=user.id, data_source=data_source, **payload)
        profile.preferences = PlayerPreference()
        self.db.add(profile)
        self.db.flush()
        return profile

    def update(self, user: User, data: PlayerProfileUpdate) -> PlayerProfile:
        profile = self.get(user)
        payload = data.model_dump(exclude_unset=True)
        if "army_levels" in payload and payload["army_levels"] is not None:
            payload["army_levels"] = data.army_levels.model_dump()  # type: ignore[union-attr]
        for k, v in payload.items():
            setattr(profile, k, v)
        self.db.flush()
        return profile

    def set_preferences(self, user: User, data: PlayerPreferenceIn) -> PlayerPreference:
        profile = self.get(user)
        if profile.preferences is None:
            profile.preferences = PlayerPreference()
        for k, v in data.model_dump().items():
            setattr(profile.preferences, k, v)
        self.db.flush()
        return profile.preferences

    def delete(self, user: User) -> None:
        self.db.delete(self.get(user))
        self.db.flush()
