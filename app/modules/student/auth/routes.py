from typing import Annotated

from fastapi import APIRouter, Depends

from app.common.general_schema import TokenPayload
from app.common.get_current_user import get_current_user
from app.modules.student.auth.contoller import (
    student_change_password_controller,
    student_forgot_password_controller,
    student_get_profile_controller,
    student_login_controller,
    student_register_controller,
    student_reset_password_controller,
)
from app.modules.student.auth.schema import (
    StudentChangePasswordModel,
    StudentForgotPasswordModel,
    StudentLoginModel,
    StudentRegisterModel,
    StudentResetPasswordModel,
)

studentAuthRouter = APIRouter()
CurrentUser = Annotated[TokenPayload, Depends(get_current_user)]


@studentAuthRouter.post("/login")
async def student_login(payload: StudentLoginModel):
    return await student_login_controller(payload)


@studentAuthRouter.post("/register")
async def student_register(payload: StudentRegisterModel):
    return await student_register_controller(payload)


@studentAuthRouter.post("/forget-password")
async def student_forgot_password(payload: StudentForgotPasswordModel):
    return await student_forgot_password_controller(payload)


@studentAuthRouter.post("/reset-password")
async def student_reset_password(payload: StudentResetPasswordModel):
    return await student_reset_password_controller(payload)


@studentAuthRouter.post("/change-password")
async def student_change_password(
    payload: StudentChangePasswordModel, current_user: CurrentUser
):
    return await student_change_password_controller(payload, current_user)


@studentAuthRouter.get("/profile")
async def student_get_profile(current_user: CurrentUser):
    return await student_get_profile_controller(current_user)
