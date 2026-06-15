"""文件浏览 API"""
import os
import cv2
import base64
import numpy as np
from pathlib import Path
from fastapi import APIRouter, Query

router = APIRouter(prefix="/files", tags=["文件"])

IMAGE_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif', '.webp', '.gif'}


@router.get("/load_image")
def load_image(path: str = Query(..., description="图片路径")):
    """从路径加载图片，返回 base64"""
    try:
        p = Path(path).expanduser().resolve()
        if not p.is_file():
            return {"error": "文件不存在", "path": str(p)}
        img = cv2.imread(str(p))
        if img is None:
            return {"error": "无法解码图片"}
        h, w = img.shape[:2]
        max_dim = 2048
        if max(h, w) > max_dim:
            scale = max_dim / max(h, w)
            img = cv2.resize(img, (int(w * scale), int(h * scale)))
        _, buf = cv2.imencode('.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 90])
        b64 = base64.b64encode(buf).decode()
        return {"image_b64": b64, "width": int(img.shape[1]), "height": int(img.shape[0]), "path": str(p)}
    except Exception as e:
        return {"error": str(e)}


@router.get("/browse")
def browse_directory(path: str = Query("/", description="目录路径")):
    """浏览目录，返回子目录和图片文件列表"""
    try:
        p = Path(path).expanduser().resolve()
        if not p.exists():
            return {"error": "路径不存在", "path": str(p)}
        if not p.is_dir():
            p = p.parent

        dirs = []
        files = []
        try:
            for item in sorted(p.iterdir()):
                if item.name.startswith('.'):
                    continue
                if item.is_dir():
                    dirs.append({"name": item.name, "path": str(item), "type": "dir"})
                elif item.suffix.lower() in IMAGE_EXTENSIONS:
                    files.append({"name": item.name, "path": str(item), "type": "file"})
        except PermissionError:
            pass

        return {
            "path": str(p),
            "parent": str(p.parent) if p.parent != p else None,
            "dirs": dirs,
            "files": files,
        }
    except Exception as e:
        return {"error": str(e)}


@router.get("/list_images")
def list_images_in_dir(path: str = Query("/"), limit: int = Query(100)):
    """列出目录中的所有图片（递归一层）"""
    try:
        p = Path(path).expanduser().resolve()
        images = []
        for item in sorted(p.iterdir()):
            if item.suffix.lower() in IMAGE_EXTENSIONS:
                images.append({"name": item.name, "path": str(item)})
            if len(images) >= limit:
                break
        return {"path": str(p), "images": images, "count": len(images)}
    except Exception as e:
        return {"error": str(e)}
