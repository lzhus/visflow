"""Pydantic 数据模型"""
from pydantic import BaseModel
from typing import Optional, Dict, Any, List


class CameraOpenRequest(BaseModel):
    camera_id: int = 0
    width: int = 1280
    height: int = 720
    fps: int = 30


class RtspOpenRequest(BaseModel):
    url: str


class PipelineRunRequest(BaseModel):
    graph: dict
    input_b64: str


class NodePreviewRequest(BaseModel):
    graph: dict
    node_id: str
    input_b64: str


class PipelineGraphData(BaseModel):
    nodes: Dict[str, Any]
    edges: List[dict]


class ProjectData(BaseModel):
    name: str
    graph: PipelineGraphData


class ProjectListItem(BaseModel):
    name: str
    path: str
