"""ROI 数据结构"""
from pydantic import BaseModel
from typing import Optional


class RoiData(BaseModel):
    enabled: bool = False
    x: int = 0
    y: int = 0
    w: int = 0
    h: int = 0
    shape: str = "rect"  # rect, circle, polygon
    points: Optional[list] = None  # 多边形顶点 [(x,y), ...]
