from pydantic import BaseModel, EmailStr, Field, ConfigDict, field_validator
import uuid
import re

class UserCreate(BaseModel):
    """
    Schema for creating a new user.
    Ensures the email is valid and the password meets complexity requirements.
    """
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: str | None = None

    @field_validator("password")
    def validate_password(cls, v, info):
        # Length check (redundant with Field but keeps clear error messaging)
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters long.")
        if re.search(r"\s", v):
            raise ValueError("Password must not contain whitespace.")
        if not re.search(r"[A-Z]", v):
            raise ValueError("Password must include at least one uppercase letter.")
        if not re.search(r"[a-z]", v):
            raise ValueError("Password must include at least one lowercase letter.")
        if not re.search(r"\d", v):
            raise ValueError("Password must include at least one digit.")
        if not re.search(r"[!@#$%^&*()_\-+=\[{\]};:'\",.<>/?\\|`~]", v):
            raise ValueError("Password must include at least one special character.")

        # Avoid extremely common passwords
        common = {
            "password", "123456", "123456789", "qwerty", "letmein", "admin",
            "welcome", "iloveyou", "12345678", "passw0rd", "12345"
        }
        if v.lower() in common:
            raise ValueError("Password is too common. Choose a more secure password.")

        # Do not allow password to equal email (case-insensitive)
        email = None
        try:
            # info may contain already-validated data in Pydantic v2
            email = (info.data or {}).get("email")
        except Exception:
            pass
        if email and v.lower() == str(email).lower():
            raise ValueError("Password must not be the same as your email.")

        return v

    @field_validator("full_name")
    def validate_full_name(cls, v: str | None):
        if v is None:
            return v

        # Normalize whitespace
        name = v.strip()
        name = re.sub(r"\s+", " ", name)

        # Length constraints
        if not (2 <= len(name) <= 50):
            raise ValueError("Full name must be between 2 and 50 characters.")

        # Allow letters, spaces, hyphens, apostrophes, and periods
        # Disallow digits and other symbols
        if not re.fullmatch(r"[A-Za-z][A-Za-z\s\-\.'’]{1,49}", name):
            raise ValueError("Full name may only contain letters, spaces, hyphens, apostrophes, and periods.")

        # Basic anti-garbage check: prevent sequences of punctuation
        if re.search(r"[-'\.]{2,}", name):
            raise ValueError("Full name contains invalid punctuation sequence.")

        return name

class UserPublic(BaseModel):
    """
    Schema for public user information.
    Excludes sensitive data like the password.
    """
    id: uuid.UUID
    email: EmailStr
    full_name: str | None = None
    is_active: bool
    is_superuser: bool

    model_config = ConfigDict(from_attributes=True)