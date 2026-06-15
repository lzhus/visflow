"""算子注册表"""
from typing import Dict, Type, List
from .base import BaseOperator, OperatorDef

_registry: Dict[str, Type[BaseOperator]] = {}


def register(op_cls: Type[BaseOperator]):
    _registry[op_cls.definition().name] = op_cls
    return op_cls


def get_operator(name: str) -> Type[BaseOperator]:
    if name not in _registry:
        raise KeyError(f"算子 '{name}' 未注册")
    return _registry[name]


def list_definitions() -> List[OperatorDef]:
    return [cls.definition() for cls in _registry.values()]


def get_categories() -> Dict[str, List[OperatorDef]]:
    cats: Dict[str, List[OperatorDef]] = {}
    for cls in _registry.values():
        d = cls.definition()
        cats.setdefault(d.category, []).append(d)
    return cats
