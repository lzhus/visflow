"""流水线执行引擎"""
import time
import base64
import cv2
import numpy as np
from io import BytesIO
from typing import Dict, Any, Optional
from .graph import PipelineGraph
from ..operators.registry import get_operator


def img_to_base64(img: np.ndarray, quality: int = 80) -> str:
    """numpy 图像转 base64 JPEG"""
    if img.dtype != np.uint8:
        img = cv2.convertScaleAbs(img)
    if len(img.shape) == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    _, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, quality])
    return base64.b64encode(buf).decode()


def img_from_base64(b64: str) -> np.ndarray:
    """base64 解码为 numpy 图像"""
    data = base64.b64decode(b64)
    arr = np.frombuffer(data, dtype=np.uint8)
    return cv2.imdecode(arr, cv2.IMREAD_COLOR)


class PipelineEngine:
    def __init__(self, graph: PipelineGraph):
        self.graph = graph

    def execute(self, input_image: np.ndarray) -> Dict[str, Any]:
        order = self.graph.topological_sort()
        outputs: Dict[str, np.ndarray] = {"__input__": input_image.copy()}
        node_results = {}

        for node_id in order:
            node = self.graph.nodes[node_id]
            op_name = node["operator"]
            params = node.get("params", {})
            src = self.graph.get_input_source(node_id) or "__input__"
            input_img = outputs.get(src)
            if input_img is None:
                continue

            roi = params.get("roi")
            if roi and roi.get("enabled") and roi.get("w", 0) > 0 and roi.get("h", 0) > 0:
                x, y, w, h = roi["x"], roi["y"], roi["w"], roi["h"]
                h_img, w_img = input_img.shape[:2]
                x, y = max(0, x), max(0, y)
                w, h = min(w, w_img - x), min(h, h_img - y)
                input_img = input_img[y:y+h, x:x+w]

            op_cls = get_operator(op_name)
            op = op_cls(params)
            t0 = time.time()
            result = op.process(input_img)
            elapsed = (time.time() - t0) * 1000

            outputs[node_id] = result
            node_results[node_id] = {
                "result_b64": img_to_base64(result),
                "elapsed_ms": round(elapsed, 1),
                "shape": list(result.shape),
            }

        return {"nodes": node_results}

    def preview_node(self, node_id: str, input_b64: str) -> Dict[str, Any]:
        """预览单个节点（不执行整个流水线）"""
        input_img = img_from_base64(input_b64)
        node = self.graph.nodes[node_id]
        op_name = node["operator"]
        params = node.get("params", {})

        roi = params.get("roi")
        if roi and roi.get("enabled") and roi.get("w", 0) > 0:
            x, y, w, h = roi["x"], roi["y"], roi["w"], roi["h"]
            h_img, w_img = input_img.shape[:2]
            x, y = max(0, x), max(0, y)
            w, h = min(w, w_img - x), min(h, h_img - y)
            input_img = input_img[y:y+h, x:x+w]

        op_cls = get_operator(op_name)
        op = op_cls(params)
        t0 = time.time()
        result = op.process(input_img)
        elapsed = (time.time() - t0) * 1000

        return {
            "result_b64": img_to_base64(result),
            "elapsed_ms": round(elapsed, 1),
            "shape": list(result.shape),
        }
