"""VisFlow — 可视化图像处理流水线"""
import os
import cv2
import numpy as np
import base64
from io import BytesIO
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .routes import camera_router, operators_router, pipeline_router, project_router

app = FastAPI(title="VisFlow", version="0.1.0",
              description="可视化图像处理流水线 — 相机采集 / 算子 / ROI / 流程拼接")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(camera_router, prefix="/api")
app.include_router(operators_router, prefix="/api")
app.include_router(pipeline_router, prefix="/api")
app.include_router(project_router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok", "version": "0.1.0"}


@app.post("/api/upload")
async def upload_image(file: UploadFile = File(...)):
    """上传测试图片"""
    contents = await file.read()
    arr = np.frombuffer(contents, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        return {"error": "无法解码图片"}
    # 缩放大图
    h, w = img.shape[:2]
    max_dim = 2048
    if max(h, w) > max_dim:
        scale = max_dim / max(h, w)
        img = cv2.resize(img, (int(w * scale), int(h * scale)))
    _, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 90])
    b64 = base64.b64encode(buf).decode()
    return {"image_b64": b64, "width": int(img.shape[1]), "height": int(img.shape[0])}


# 挂载前端静态文件
frontend_dist = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.exists(frontend_dist):
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        import os as _os
        path = _os.path.join(frontend_dist, full_path)
        if _os.path.isfile(path):
            from fastapi.responses import FileResponse
            return FileResponse(path)
        return FileResponse(_os.path.join(frontend_dist, "index.html"))
