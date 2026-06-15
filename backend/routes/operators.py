"""算子 API 路由"""
from fastapi import APIRouter
from ..operators import get_categories, list_definitions

router = APIRouter(prefix="/operators", tags=["算子"])


@router.get("/categories")
def operator_categories():
    return {"categories": {k: [d.__dict__ for d in v] for k, v in get_categories().items()}}


@router.get("/list")
def operator_list():
    return {"operators": [d.__dict__ for d in list_definitions()]}
