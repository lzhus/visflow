"""流水线 JSON 序列化"""
import json
from pathlib import Path
from .graph import PipelineGraph


def graph_to_dict(graph: PipelineGraph) -> dict:
    return {
        "nodes": {
            nid: {"operator": d["operator"], "params": d.get("params", {}),
                  "position": d.get("position", {"x": 0, "y": 0})}
            for nid, d in graph.nodes.items()
        },
        "edges": [{"source": s, "target": t, "source_port": sp, "target_port": tp}
                  for s, t, sp, tp in graph.edges],
    }


def dict_to_graph(data: dict) -> PipelineGraph:
    g = PipelineGraph()
    for nid, nd in data.get("nodes", {}).items():
        g.add_node(nid, nd)
    for e in data.get("edges", []):
        g.add_edge(e["source"], e["target"], e.get("source_port", 0), e.get("target_port", 0))
    return g


def save_project(graph: PipelineGraph, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(graph_to_dict(graph), ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def load_project(path: Path) -> PipelineGraph:
    return dict_to_graph(json.loads(path.read_text(encoding="utf-8")))
