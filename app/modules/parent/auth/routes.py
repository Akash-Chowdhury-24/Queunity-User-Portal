from typing import Annotated

from fastapi import APIRouter, Depends

from app.common.general_schema import TokenPayload
from app.common.get_current_user import get_current_user
from app.modules.parent.auth.controller import (
    parent_change_password_controller,
    parent_forgot_password_controller,
    parent_get_profile_controller,
    parent_login_controller,
    parent_register_controller,
    parent_reset_password_controller,
)
from app.modules.parent.auth.schema import (
    ParentChangePasswordModel,
    ParentForgotPasswordModel,
    ParentLoginModel,
    ParentRegisterModel,
    ParentResetPasswordModel,
)

parentAuthRouter = APIRouter()
CurrentUser = Annotated[TokenPayload, Depends(get_current_user)]


@parentAuthRouter.post("/login")
async def parent_login(payload: ParentLoginModel):
    return await parent_login_controller(payload)


@parentAuthRouter.post("/register")
async def parent_register(payload: ParentRegisterModel):
    return await parent_register_controller(payload)


@parentAuthRouter.post("/forget-password")
async def parent_forgot_password(payload: ParentForgotPasswordModel):
    return await parent_forgot_password_controller(payload)


@parentAuthRouter.post("/reset-password")
async def parent_reset_password(payload: ParentResetPasswordModel):
    return await parent_reset_password_controller(payload)


@parentAuthRouter.post("/change-password")
async def parent_change_password(
    payload: ParentChangePasswordModel, current_user: CurrentUser
):
    return await parent_change_password_controller(payload, current_user)


@parentAuthRouter.get("/profile")
async def parent_get_profile(current_user: CurrentUser):
    return await parent_get_profile_controller(current_user)
