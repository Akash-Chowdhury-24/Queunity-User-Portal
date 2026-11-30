from typing import Annotated

from fastapi import APIRouter, Depends
from starlette.status import HTTP_200_OK

from app.common.general_schema import TokenPayload
from app.common.get_current_user import get_current_user
from app.modules.parent.dashboard.controller import get_parent_dashboard_controller

parentDashboardRouter = APIRouter()
CurrentUser = Annotated[TokenPayload, Depends(get_current_user)]


@parentDashboardRouter.get("", status_code=HTTP_200_OK)
async def get_parent_dashboard(current_user: CurrentUser):
    return await get_parent_dashboard_controller(current_user)
