
from pydantic import BaseModel, Field, model_validator
from typing import Literal
from datetime import date

class ContactRequest(BaseModel):

    fullName: str = Field(min_length=2, max_length=150)

    gender: Literal["Male", "Female"]

    dateOfBirth: date

    profession: Literal["Student", "Professional"]

    collegeName: str | None = None

    professionDescription: str | None = None

    contactNumber: str = Field(min_length=10, max_length=20)

    contactAddress: str = Field(min_length=5, max_length=500)

    @model_validator(mode="after")
    def validate_profession(self):

        if self.profession == "Student":
            if not self.collegeName:
                raise ValueError("College name is required")

        if self.profession == "Professional":
            if not self.professionDescription:
                raise ValueError(
                    "Profession description is required"
                )

        return self
