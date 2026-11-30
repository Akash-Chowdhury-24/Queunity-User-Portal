from typing import Any

from pydantic import BaseModel, Field


class ParentDashboardOut(BaseModel):
    totalCases: int = Field(ge=0)
    resolvedCases: int = Field(ge=0)
    activeCases: int = Field(ge=0)
    latestStudents: list[dict[str, Any]] = Field(default_factory=list)
