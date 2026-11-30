from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, Query, UploadFile
from pydantic import ValidationError
from starlette.status import HTTP_200_OK, HTTP_201_CREATED

from app.common.general_schema import TokenPayload
from app.common.get_current_user import get_current_user
from app.common.pagination import ListQuery, list_query
from app.core.exceptions import APIException
from app.modules.parent.cases.case.controller import (
    create_case_controller,
    delete_case_controller,
    get_all_cases_controller,
    get_case_by_id_controller,
    list_charities_controller,
    list_grade_students_controller,
    list_grades_controller,
    list_offense_sub_categories_controller,
    list_offenses_controller,
    list_school_students_controller,
    list_schools_controller,
    update_case_stage1_controller,
    update_case_stage5_controller,
    update_case_stage6_controller,
)
from app.modules.parent.cases.case.schema import (
    CaseStage1Create,
    CaseStage5Update,
    CaseStage6Update,
)
from app.modules.parent.cases.common import reshape_validation_errors
from app.modules.parent.cases.schema.enums import (
    CaseStatus,
    CharityInvolvement,
    CharityType,
    PoliceInvolvement,
)

parentCasesRouter = APIRouter()
parentCaseLookupsRouter = APIRouter()
CurrentUser = Annotated[TokenPayload, Depends(get_current_user)]


@parentCaseLookupsRouter.get("/schools", status_code=HTTP_200_OK)
async def list_schools(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
):
    return await list_schools_controller(current_user, query)


@parentCaseLookupsRouter.get("/grades", status_code=HTTP_200_OK)
async def list_grades(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
    schoolId: Annotated[str, Query(description="School UUID to list grades for")],
):
    return await list_grades_controller(current_user, query, school_id=schoolId)


@parentCaseLookupsRouter.get("/school-students", status_code=HTTP_200_OK)
async def list_school_students(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
    schoolId: Annotated[str, Query(description="School UUID to list students for")],
):
    return await list_school_students_controller(
        current_user, query, school_id=schoolId
    )


@parentCaseLookupsRouter.get("/grade-students", status_code=HTTP_200_OK)
async def list_grade_students(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
    schoolId: Annotated[str, Query(description="School UUID")],
    gradeId: Annotated[str, Query(description="Grade UUID within that school")],
):
    return await list_grade_students_controller(
        current_user, query, school_id=schoolId, grade_id=gradeId
    )


@parentCaseLookupsRouter.get("/offenses", status_code=HTTP_200_OK)
async def list_offenses(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
):
    return await list_offenses_controller(current_user, query)


@parentCaseLookupsRouter.get("/offense-sub-categories", status_code=HTTP_200_OK)
async def list_offense_sub_categories(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
    offenseId: Annotated[
        str | None,
        Query(description="Optional offense UUID to filter sub categories"),
    ] = None,
):
    return await list_offense_sub_categories_controller(
        current_user, query, offense_id=offenseId
    )


@parentCaseLookupsRouter.get("/charities", status_code=HTTP_200_OK)
async def list_charities(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
):
    return await list_charities_controller(current_user, query)


@parentCasesRouter.post("", status_code=HTTP_201_CREATED)
async def create_case(payload: CaseStage1Create, current_user: CurrentUser):
    return await create_case_controller(payload, current_user)


@parentCasesRouter.get("", status_code=HTTP_200_OK)
async def get_all_cases(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
    status: CaseStatus | None = Query(
        default=None,
        description="Filter by PENDING or RESOLVED",
    ),
    draft: bool | None = Query(
        default=None,
        description="true for in-progress cases, false for submitted cases",
    ),
    schoolId: str | None = Query(default=None),
    charityId: str | None = Query(default=None),
    offenseId: str | None = Query(default=None),
    offenseSubCategoryId: str | None = Query(default=None),
    victimId: str | None = Query(
        default=None,
        description="Filter by one of your children",
    ),
):
    return await get_all_cases_controller(
        current_user,
        query,
        status=status,
        draft=draft,
        school_id=schoolId,
        charity_id=charityId,
        offense_id=offenseId,
        offense_sub_category_id=offenseSubCategoryId,
        victim_id=victimId,
    )


@parentCasesRouter.get("/{case_id}", status_code=HTTP_200_OK)
async def get_case_by_id(case_id: str, current_user: CurrentUser):
    return await get_case_by_id_controller(current_user, case_id)


@parentCasesRouter.patch("/{case_id}/stage1", status_code=HTTP_200_OK)
async def update_case_stage1(
    case_id: str,
    payload: CaseStage1Create,
    current_user: CurrentUser,
):
    return await update_case_stage1_controller(case_id, payload, current_user)


@parentCasesRouter.patch("/{case_id}/stage5", status_code=HTTP_200_OK)
async def update_case_stage5(
    case_id: str,
    current_user: CurrentUser,
    charityInvolvement: Annotated[CharityInvolvement, Form()],
    policeInvolvement: Annotated[PoliceInvolvement, Form()],
    charityId: Annotated[str | None, Form()] = None,
    charityNameFallback: Annotated[str | None, Form()] = None,
    charityTypeRequested: Annotated[CharityType | None, Form()] = None,
    charityInvolvementReason: Annotated[str | None, Form()] = None,
    policeReportNumber: Annotated[str | None, Form()] = None,
    policeOfficerName: Annotated[str | None, Form()] = None,
    policeStationDepartment: Annotated[str | None, Form()] = None,
    policeReportDate: Annotated[str | None, Form()] = None,
    policeReportImageUrl: Annotated[str | None, Form()] = None,
    policeReportImage: Annotated[UploadFile | None, File()] = None,
):
    parsed_date = None
    if policeReportDate:
        try:
            parsed_date = date.fromisoformat(policeReportDate)
        except ValueError as exc:
            raise APIException(
                status_code=400,
                message="policeReportDate must be a valid ISO date (YYYY-MM-DD)",
            ) from exc

    try:
        payload = CaseStage5Update(
            charityInvolvement=charityInvolvement,
            charityId=charityId,
            charityNameFallback=charityNameFallback,
            charityTypeRequested=charityTypeRequested,
            charityInvolvementReason=charityInvolvementReason,
            policeInvolvement=policeInvolvement,
            policeReportNumber=policeReportNumber,
            policeOfficerName=policeOfficerName,
            policeStationDepartment=policeStationDepartment,
            policeReportDate=parsed_date,
            policeReportImageUrl=policeReportImageUrl,
        )
    except ValidationError as exc:
        raise APIException(
            status_code=422,
            message="Validation error",
            errors=reshape_validation_errors(exc),
        ) from exc

    return await update_case_stage5_controller(
        case_id, payload, policeReportImage, current_user
    )


@parentCasesRouter.patch("/{case_id}/stage6", status_code=HTTP_200_OK)
async def update_case_stage6(
    case_id: str,
    payload: CaseStage6Update,
    current_user: CurrentUser,
):
    return await update_case_stage6_controller(case_id, payload, current_user)


@parentCasesRouter.delete("/{case_id}", status_code=HTTP_200_OK)
async def delete_case(case_id: str, current_user: CurrentUser):
    return await delete_case_controller(current_user, case_id)
