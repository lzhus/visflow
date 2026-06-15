"""相机管理器"""
import cv2
import numpy as np
from typing import Optional, List


class CameraManager:
    def __init__(self):
        self.cap: Optional[cv2.VideoCapture] = None
        self.source_type: str = ""
        self.source_id: str = ""
        self._running = False

    def list_cameras(self) -> List[dict]:
        """枚举可用 USB 相机"""
        cameras = []
        # 尝试 /dev/video0 ~ /dev/video9
        import os, glob
        devices = sorted(glob.glob("/dev/video*"))
        for dev in devices:
            try:
                idx = int(dev.replace("/dev/video", ""))
                cap = cv2.VideoCapture(idx)
                if cap.isOpened():
                    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                    cameras.append({"id": idx, "name": dev, "width": w, "height": h})
                cap.release()
            except Exception:
                pass
        return cameras

    def open(self, camera_id: int = 0, width: int = 1280, height: int = 720, fps: int = 30):
        self.close()
        self.source_type = "usb"
        self.source_id = str(camera_id)
        self.cap = cv2.VideoCapture(camera_id)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, fps)

    def open_rtsp(self, url: str):
        self.close()
        self.source_type = "rtsp"
        self.source_id = url
        self.cap = cv2.VideoCapture(url)

    def grab_frame(self) -> Optional[np.ndarray]:
        if self.cap is None or not self.cap.isOpened():
            return None
        ret, frame = self.cap.read()
        return frame if ret else None

    def close(self):
        if self.cap:
            self.cap.release()
            self.cap = None
        self.source_type = ""
        self.source_id = ""

    @property
    def is_open(self) -> bool:
        return self.cap is not None and self.cap.isOpened()

    @property
    def info(self) -> dict:
        if not self.is_open:
            return {"open": False}
        return {
            "open": True,
            "source_type": self.source_type,
            "source_id": self.source_id,
            "width": int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            "height": int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            "fps": self.cap.get(cv2.CAP_PROP_FPS),
        }


# 全局单例
camera_manager = CameraManager()
