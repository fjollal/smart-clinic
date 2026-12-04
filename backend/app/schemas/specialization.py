
from pydantic import BaseModel, ConfigDict, Field


class SpecializationCreate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(
        default=None,
        max_length=500
    )


class SpecializationUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    name: str = Field(min_length=2, max_length=100)
    description: str | None = Field(
        default=None,
        max_length=500
    )


class SpecializationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
