"""流水线 API 路由"""
import cv2
import numpy as np
from fastapi import APIRouter
from ..models import PipelineRunRequest, NodePreviewRequest
from ..pipeline import PipelineEngine, dict_to_graph, img_from_base64

router = APIRouter(prefix="/pipeline", tags=["流水线"])


@router.post("/run")
def run_pipeline(req: PipelineRunRequest):
    graph = dict_to_graph(req.graph)
    engine = PipelineEngine(graph)
    input_img = img_from_base64(req.input_b64)
    return engine.execute(input_img)


@router.post("/preview")
def preview_node(req: NodePreviewRequest):
    graph = dict_to_graph(req.graph)
    engine = PipelineEngine(graph)
    return engine.preview_node(req.node_id, req.input_b64)


@router.post("/validate")
def validate_graph(req: dict):
    """验证流水线图是否有环"""
    from ..pipeline import PipelineGraph, dict_to_graph
    try:
        g = dict_to_graph(req)
        g.topological_sort()
        return {"valid": True, "node_count": len(g.nodes), "edge_count": len(g.edges)}
    except ValueError as e:
        return {"valid": False, "error": str(e)}
