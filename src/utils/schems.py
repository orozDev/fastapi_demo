from typing import Optional

from pydantic import BaseModel


class PaginationSchema(BaseModel):

    page: Optional[int]
    page_size: Optional[int]