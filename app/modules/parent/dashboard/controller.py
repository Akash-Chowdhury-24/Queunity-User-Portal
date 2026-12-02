import asyncio

from app.common.general_schema import TokenPayload
from app.common.location import LOCATION_INCLUDE
from app.common.response import success_response
from app.core.database import prisma
from app.core.exceptions import APIException
from app.modules.parent.cases.common import parent_cases_filter
from app.modules.parent.child.utils import public_children_with_case_counts
from app.modules.parent.dashboard.schema import ParentDashboardOut

PARENT_ROLE = "parent"

DASHBOARD_STUDENT_INCLUDE = {
    "school": {"include": LOCATION_INCLUDE},
    "grade": True,
    **LOCATION_INCLUDE,
}


async def _get_parent(current_user: TokenPayload):
    if current_user.role != PARENT_ROLE:
        raise APIException(status_code=403, message="Only parents can access the dashboard")

    parent = await prisma.parent.find_unique(where={"id": current_user.id})
    if not parent:
        raise APIException(status_code=401, message="Parent not found")
    return parent


async def get_parent_dashboard_controller(current_user: TokenPayload):
    parent = await _get_parent(current_user)
    case_where = parent_cases_filter(parent.id)

    total_cases, resolved_cases, active_cases, students = await asyncio.gather(
        prisma.case.count(where=case_where),
        prisma.case.count(where={**case_where, "status": "RESOLVED"}),
        prisma.case.count(
            where={
                **case_where,
                "OR": [
                    {"status": "PENDING"},
                    {"status": None},
                ],
            }
        ),
        prisma.student.find_many(
            where={"parentId": parent.id},
            include=DASHBOARD_STUDENT_INCLUDE,
            order={"createdAt": "desc"},
            take=3,
        ),
    )

    data = ParentDashboardOut(
        totalCases=total_cases,
        resolvedCases=resolved_cases,
        activeCases=active_cases,
        latestStudents=await public_children_with_case_counts(students),
    )
    return success_response(
        message="Dashboard fetched successfully",
        data=data.model_dump(mode="json"),
    )
