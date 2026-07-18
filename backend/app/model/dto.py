from pydantic import BaseModel
from typing import Generic, TypeVar, Optional, List

T = TypeVar('T')

class PageMetadata(BaseModel):
    page: int
    size: int
    total_item: int
    total_page: int

class WebResponse(BaseModel, Generic[T]):
    data: Optional[T] = None
    paging: Optional[PageMetadata] = None
    errors: Optional[str] = None
