import asyncio

from app.common.general_schema import TokenPayload
from app.common.pagination import (
    ListQuery,
    contains,
    merge_filters,
    paginated_data,
    prisma_paging,
)
from app.common.response import success_response
from app.core.database import prisma
from app.core.exceptions import APIException
from app.modules.parent.cases.common import get_current_parent, parent_cases_filter
from app.modules.parent.cases.resolution.schema import (
    AccusedOut,
    ResolutionDesired,
    ResolutionResponseModel,
    VictimOut,
)

RESOLUTION_INCLUDE = {
    "case": {
        "include": {
            "victim": {"include": {"grade": True}},
            "suspects": True,
        }
    },
    "counselors": True,
    "schoolRepresentatives": True,
    "otherStudents": {"include": {"grade": True}},
    "otherGrades": True,
}


def _as_desired(value) -> ResolutionDesired | None:
    if value is None:
        return None
    return ResolutionDesired(value if isinstance(value, str) else value.value)


def _to_response(record) -> dict:
    case = getattr(record, "case", None)
    return ResolutionResponseModel(
        id=record.id,
        caseId=record.caseId,
        caseName=getattr(case, "caseName", None),
        resolutionDesired=_as_desired(getattr(case, "resolutionDesired", None)),
        resolutionType=record.resolutionType,
        parents=record.parents or [],
        victim=VictimOut.model_validate(case.victim) if case and case.victim else None,
        accused=[
            AccusedOut.model_validate(suspect)
            for suspect in ((case.suspects or []) if case else [])
        ],
        counselors=record.counselors or [],
        schoolRepresentatives=record.schoolRepresentatives or [],
        addOtherStudent=record.addOtherStudent,
        otherStudentBy=record.otherStudentBy,
        otherStudents=record.otherStudents or [],
        otherGrades=record.otherGrades or [],
        dateTimeLocations=record.dateTimeLocations or [],
        disciplinaryActionShouldBeThere=record.disciplinaryActionShouldBeThere,
        disciplinaryActions=record.disciplinaryActions or [],
        createdAt=record.createdAt,
        updatedAt=record.updatedAt,
    ).model_dump(mode="json")


def _belongs_to_parent(record, parent_id: str) -> bool:
    case = getattr(record, "case", None)
    victim = getattr(case, "victim", None) if case else None
    return bool(victim and getattr(victim, "parentId", None) == parent_id)


async def get_all_resolutions_controller(current_user: TokenPayload, query: ListQuery):
    parent = await get_current_parent(current_user)

    where = merge_filters(
        {"case": {"is": parent_cases_filter(parent.id)}},
        {"case": {"is": {"caseName": contains(query.search)}}} if query.search else None,
    )

    records, total = await asyncio.gather(
        prisma.caseresolution.find_many(
            where=where,
            include=RESOLUTION_INCLUDE,
            order={"createdAt": "desc"},
            **prisma_paging(query.skip, query.limit),
        ),
        prisma.caseresolution.count(where=where),
    )

    return success_response(
        message="Resolutions fetched successfully",
        data=paginated_data(
            items=[_to_response(record) for record in records],
            total=total,
            skip=query.skip,
            limit=query.limit,
        ),
    )


async def get_resolution_by_case_controller(current_user: TokenPayload, case_id: str):
    parent = await get_current_parent(current_user)

    case = await prisma.case.find_first(
        where={"id": case_id, **parent_cases_filter(parent.id)},
    )
    if not case:
        raise APIException(status_code=404, message="Case not found")

    record = await prisma.caseresolution.find_unique(
        where={"caseId": case_id},
        include=RESOLUTION_INCLUDE,
    )
    if not record:
        raise APIException(status_code=404, message="Resolution not found")

    return success_response(
        message="Resolution fetched successfully",
        data=_to_response(record),
    )


async def get_resolution_by_id_controller(
    current_user: TokenPayload, resolution_id: str
):
    parent = await get_current_parent(current_user)

    record = await prisma.caseresolution.find_unique(
        where={"id": resolution_id},
        include=RESOLUTION_INCLUDE,
    )
    if not record or not _belongs_to_parent(record, parent.id):
        raise APIException(status_code=404, message="Resolution not found")

    return success_response(
        message="Resolution fetched successfully",
        data=_to_response(record),
    )
