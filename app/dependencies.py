from dataclasses import dataclass
from functools import lru_cache
from typing import Annotated

from fastapi import Depends, HTTPException, Query

from .config import Settings, get_settings
from .repository import OrderRepository
from .service import OrderService

SettingsDep = Annotated[Settings, Depends(get_settings)]


@lru_cache
def get_repository() -> OrderRepository:
    return OrderRepository()


def get_service(
    repository: Annotated[OrderRepository, Depends(get_repository)],
) -> OrderService:
    return OrderService(repository)


ServiceDep = Annotated[OrderService, Depends(get_service)]


@dataclass
class Pagination:
    limit: int
    offset: int


def pagination_params(
    settings: SettingsDep,
    limit: Annotated[int | None, Query(ge=1)] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> Pagination:
    if limit is not None and limit > settings.max_page_size:
        raise HTTPException(422, f"limit не должен превышать {settings.max_page_size}")
    return Pagination(
        min(settings.default_page_size, settings.max_page_size)
        if limit is None
        else limit,
        offset,
    )


PaginationDep = Annotated[Pagination, Depends(pagination_params)]
