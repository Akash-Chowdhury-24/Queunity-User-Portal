from typing import Annotated

from fastapi import APIRouter, Depends
from starlette.status import HTTP_200_OK

from app.common.general_schema import TokenPayload
from app.common.get_current_user import get_current_user
from app.common.pagination import ListQuery, list_query
from app.modules.parent.cases.resolution.controller import (
    get_all_resolutions_controller,
    get_resolution_by_case_controller,
    get_resolution_by_id_controller,
)

parentResolutionsRouter = APIRouter()
CurrentUser = Annotated[TokenPayload, Depends(get_current_user)]


@parentResolutionsRouter.get("", status_code=HTTP_200_OK)
async def get_all_resolutions(
    current_user: CurrentUser,
    query: Annotated[ListQuery, Depends(list_query)],
):
    return await get_all_resolutions_controller(current_user, query)


@parentResolutionsRouter.get("/case/{case_id}", status_code=HTTP_200_OK)
async def get_resolution_by_case(case_id: str, current_user: CurrentUser):
    return await get_resolution_by_case_controller(current_user, case_id)


@parentResolutionsRouter.get("/{resolution_id}", status_code=HTTP_200_OK)
async def get_resolution_by_id(resolution_id: str, current_user: CurrentUser):
    return await get_resolution_by_id_controller(current_user, resolution_id)
