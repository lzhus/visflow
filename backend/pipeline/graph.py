"""有向无环图（DAG）与拓扑排序"""
from typing import Dict, List, Set, Optional
from collections import defaultdict, deque


class PipelineGraph:
    def __init__(self):
        self.nodes: Dict[str, dict] = {}
        self.edges: List[tuple] = []  # (source, target, source_port, target_port)
        self.adj_out: Dict[str, List[str]] = defaultdict(list)
        self.adj_in: Dict[str, List[str]] = defaultdict(list)

    def add_node(self, node_id: str, data: dict):
        self.nodes[node_id] = data

    def remove_node(self, node_id: str):
        if node_id not in self.nodes:
            return
        del self.nodes[node_id]
        self.edges = [e for e in self.edges if e[0] != node_id and e[1] != node_id]
        self.adj_out.pop(node_id, None)
        self.adj_in.pop(node_id, None)
        for k in list(self.adj_out):
            self.adj_out[k] = [n for n in self.adj_out[k] if n != node_id]
        for k in list(self.adj_in):
            self.adj_in[k] = [n for n in self.adj_in[k] if n != node_id]

    def add_edge(self, source: str, target: str, source_port: int = 0, target_port: int = 0):
        self.edges.append((source, target, source_port, target_port))
        self.adj_out[source].append(target)
        self.adj_in[target].append(source)

    def remove_edge(self, source: str, target: str, source_port: int = 0, target_port: int = 0):
        self.edges = [e for e in self.edges
                      if not (e[0] == source and e[1] == target
                              and e[2] == source_port and e[3] == target_port)]
        if source in self.adj_out and target in self.adj_out[source]:
            self.adj_out[source].remove(target)
        if target in self.adj_in and source in self.adj_in[target]:
            self.adj_in[target].remove(source)

    def topological_sort(self) -> List[str]:
        in_degree = {n: len(self.adj_in.get(n, [])) for n in self.nodes}
        queue = deque([n for n, d in in_degree.items() if d == 0])
        result = []
        while queue:
            node = queue.popleft()
            result.append(node)
            for nb in self.adj_out.get(node, []):
                in_degree[nb] -= 1
                if in_degree[nb] == 0:
                    queue.append(nb)
        if len(result) != len(self.nodes):
            raise ValueError("图中存在环路，无法执行")
        return result

    def get_input_source(self, node_id: str) -> Optional[str]:
        for src, tgt, _, _ in self.edges:
            if tgt == node_id:
                return src
        return None
