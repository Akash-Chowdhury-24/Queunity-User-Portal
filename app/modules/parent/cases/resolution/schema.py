from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.modules.parent.cases.schema.enums import ResolutionDesired


class ResolutionType(str, Enum):
    RESTORATIVE_CIRCLE = "RESTORATIVE_CIRCLE"
    RESTORATIVE_CONFERENCE = "RESTORATIVE_CONFERENCE"


class OtherStudentBy(str, Enum):
    GRADE = "GRADE"
    INDIVIDUAL = "INDIVIDUAL"


class DateTimeLocation(BaseModel):
    date: date
    time: str
    city: str
    state: str
    addressLine1: str
    addressLine2: str | None = None


class GradeSimpleOut(BaseModel):
    id: str
    gradeName: str

    model_config = ConfigDict(from_attributes=True)


class StaffSimpleOut(BaseModel):
    id: str
    firstName: str
    lastName: str
    email: EmailStr | None = None
    phoneNumber: str | None = None
    avatarUrl: str | None = None

    model_config = ConfigDict(from_attributes=True)


class VictimOut(BaseModel):
    id: str
    firstName: str
    lastName: str
    photoUrl: str | None = None
    gradeId: str | None = None
    grade: GradeSimpleOut | None = None

    model_config = ConfigDict(from_attributes=True)


class OtherStudentOut(BaseModel):
    id: str
    firstName: str
    lastName: str
    photoUrl: str | None = None
    gradeId: str | None = None
    grade: GradeSimpleOut | None = None

    model_config = ConfigDict(from_attributes=True)


class AccusedOut(BaseModel):
    id: str
    isKnown: bool
    relationship: str | None = None
    studentName: str | None = None
    studentImageUrl: str | None = None
    grade: str | None = None
    personName: str | None = None
    personType: str | None = None
    gender: str | None = None

    model_config = ConfigDict(from_attributes=True)


class ResolutionResponseModel(BaseModel):
    id: str
    caseId: str
    caseName: str | None = None
    resolutionDesired: ResolutionDesired | None = None
    resolutionType: ResolutionType | None = None
    parents: list[str] = Field(default_factory=list)
    victim: VictimOut | None = None
    accused: list[AccusedOut] = Field(default_factory=list)
    counselors: list[StaffSimpleOut] = Field(default_factory=list)
    schoolRepresentatives: list[StaffSimpleOut] = Field(default_factory=list)
    addOtherStudent: bool = False
    otherStudentBy: OtherStudentBy | None = None
    otherStudents: list[OtherStudentOut] = Field(default_factory=list)
    otherGrades: list[GradeSimpleOut] = Field(default_factory=list)
    dateTimeLocations: list[DateTimeLocation] = Field(default_factory=list)
    disciplinaryActionShouldBeThere: bool = False
    disciplinaryActions: list[str] = Field(default_factory=list)
    createdAt: datetime
    updatedAt: datetime

    model_config = ConfigDict(from_attributes=True)

    @field_validator("dateTimeLocations", mode="before")
    @classmethod
    def coerce_locations(cls, value):
        if value is None:
            return []
        if hasattr(value, "data"):
            return value.data or []
        return value

    @field_validator(
        "parents",
        "accused",
        "counselors",
        "schoolRepresentatives",
        "otherStudents",
        "otherGrades",
        "disciplinaryActions",
        mode="before",
    )
    @classmethod
    def coerce_lists(cls, value):
        return value or []
