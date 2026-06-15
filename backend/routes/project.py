"""项目管理 API"""
from fastapi import APIRouter
from ..config import PROJECT_DIR
from ..pipeline import save_project, load_project, graph_to_dict
from ..models import ProjectData

router = APIRouter(prefix="/projects", tags=["项目"])


@router.get("/list")
def list_projects():
    projects = []
    for p in sorted(PROJECT_DIR.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True):
        projects.append({"name": p.stem, "path": str(p.relative_to(PROJECT_DIR)),
                         "mtime": p.stat().st_mtime})
    return {"projects": projects}


@router.post("/save")
def save_project_api(data: ProjectData):
    from ..pipeline import dict_to_graph
    g = dict_to_graph(data.graph.dict())
    path = save_project(g, PROJECT_DIR / f"{data.name}.json")
    return {"status": "ok", "path": str(path)}


@router.get("/load/{name}")
def load_project_api(name: str):
    path = PROJECT_DIR / f"{name}.json"
    if not path.exists():
        return {"error": "项目不存在", "name": name}
    g = load_project(path)
    return {"graph": graph_to_dict(g)}


@router.delete("/delete/{name}")
def delete_project_api(name: str):
    path = PROJECT_DIR / f"{name}.json"
    if path.exists():
        path.unlink()
    return {"status": "ok"}
