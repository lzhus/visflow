"""算子基类"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import numpy as np


@dataclass
class OperatorParam:
    name: str
    label: str
    type: str  # int, float, bool, select, slider, roi
    default: Any
    min: Optional[float] = None
    max: Optional[float] = None
    step: Optional[float] = None
    options: Optional[List[str]] = None
    description: str = ""


@dataclass
class OperatorDef:
    name: str
    label: str
    category: str
    description: str
    params: List[OperatorParam] = field(default_factory=list)
    inputs: int = 1
    outputs: int = 1


class BaseOperator(ABC):
    def __init__(self, params: Optional[Dict[str, Any]] = None):
        self.params = params or {}

    @abstractmethod
    def process(self, image: np.ndarray, **kwargs) -> np.ndarray: ...

    def get_param(self, name: str, default: Any = None) -> Any:
        return self.params.get(name, default)

    @classmethod
    @abstractmethod
    def definition(cls) -> OperatorDef: ...
