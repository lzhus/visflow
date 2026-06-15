"""相机 API 路由"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from ..camera import camera_manager, stream_camera
from ..models import CameraOpenRequest, RtspOpenRequest

router = APIRouter(prefix="/camera", tags=["相机"])


@router.get("/list")
def list_cameras():
    return {"cameras": camera_manager.list_cameras()}


@router.get("/info")
def camera_info():
    return camera_manager.info


@router.post("/open")
def open_camera(req: CameraOpenRequest):
    camera_manager.open(req.camera_id, req.width, req.height, req.fps)
    return {"status": "ok", "info": camera_manager.info}


@router.post("/open_rtsp")
def open_rtsp(req: RtspOpenRequest):
    camera_manager.open_rtsp(req.url)
    return {"status": "ok", "info": camera_manager.info}


@router.post("/close")
def close_camera():
    camera_manager.close()
    return {"status": "ok"}


@router.websocket("/stream")
async def camera_stream(ws: WebSocket):
    await ws.accept()
    try:
        await stream_camera(ws)
    except WebSocketDisconnect:
        pass
