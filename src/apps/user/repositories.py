from src.apps.user.api.schemas import CreateUserSchema
from src.apps.user.models import User
from src.packages.repositories import BaseRepository
from src.utils.schems import PaginationSchema
from src.utils.utils import get_password_hash


class UserRepository(BaseRepository):

    def create(self, data: CreateUserSchema):
        data['password'] = get_password_hash(data.get('password'))

    def update(self, **kwargs):
        ...

    async def get_list(self, params: PaginationSchema):
        await self.db.query(User).all()

    def get_one(self):...

    def delete(self, **kwargs):...


