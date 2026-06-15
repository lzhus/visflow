"""VisFlow 配置"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent.resolve()
DATA_DIR = Path(os.environ.get("VISFLOW_DATA", BASE_DIR.parent / "data"))
PROJECT_DIR = DATA_DIR / "projects"
IMAGE_DIR = DATA_DIR / "images"

for d in [DATA_DIR, PROJECT_DIR, IMAGE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

CAMERA_DEFAULT_WIDTH = 1280
CAMERA_DEFAULT_HEIGHT = 720
CAMERA_DEFAULT_FPS = 30
STREAM_JPEG_QUALITY = 80
STREAM_MAX_FPS = 15
