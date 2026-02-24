from fastapi import APIRouter, Depends, Request

from src.apps.user.repositories import UserRepository
from src.packages.servieces import injectRepository
from src.utils.schems import PaginationSchema

router = APIRouter()


@router.get('/')
async def list_user(
        request: Request,
        params: PaginationSchema,
        user_repository: UserRepository = Depends(injectRepository(UserRepository))
):
    return await user_repository.get_list(params)