
from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
    model_validator,
)

from app.schemas.specialization import (
    SpecializationResponse,
)


class DoctorCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    first_name: str = Field(min_length=2, max_length=100)
    last_name: str = Field(min_length=2, max_length=100)

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    specialization_id: int = Field(gt=0)

    phone: str | None = Field(
        default=None,
        max_length=30,
    )

    bio: str | None = Field(
        default=None,
        max_length=1000,
    )

    is_available: bool = True

    @field_validator(
        "first_name",
        "last_name",
        "phone",
        "bio",
        mode="before",
    )
    @classmethod
    def strip_whitespace(cls, value):
        if isinstance(value, str):
            return value.strip()

        return value

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        return value.lower()

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:

        if not any(char.isupper() for char in value):
            raise ValueError(
                "Password must contain an uppercase letter"
            )

        if not any(char.islower() for char in value):
            raise ValueError(
                "Password must contain a lowercase letter"
            )

        if not any(char.isdigit() for char in value):
            raise ValueError(
                "Password must contain a number"
            )

        if not any(
            not char.isalnum() and not char.isspace()
            for char in value
        ):
            raise ValueError(
                "Password must contain a special character"
            )

        return value


class DoctorUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    first_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    last_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
    )

    email: EmailStr | None = None

    specialization_id: int | None = Field(
        default=None,
        gt=0,
    )

    phone: str | None = Field(
        default=None,
        max_length=30,
    )

    bio: str | None = Field(
        default=None,
        max_length=1000,
    )

    is_available: bool | None = None

    @field_validator("email")
    @classmethod
    def normalize_email(cls, value):
        return value.lower() if value else value

    @model_validator(mode="after")
    def validate_update(self):

        if not self.model_fields_set:
            raise ValueError(
                "At least one field must be provided"
            )

        required_fields = {
            "first_name",
            "last_name",
            "email",
            "specialization_id",
            "is_available",
        }

        for field in required_fields:
            if (
                field in self.model_fields_set
                and getattr(self, field) is None
            ):
                raise ValueError(
                    f"{field} cannot be null"
                )

        return self


class DoctorStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    is_active: bool


class DoctorPublicResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    bio: str | None
    is_available: bool

    specialization: SpecializationResponse


class DoctorResponse(DoctorPublicResponse):

    user_id: int
    email: EmailStr
    phone: str | None
    is_active: bool
