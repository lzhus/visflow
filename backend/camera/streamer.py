"""WebSocket 相机推流"""
import asyncio
import cv2
import base64
from fastapi import WebSocket
from .manager import camera_manager


async def stream_camera(websocket: WebSocket, quality: int = 80, max_fps: int = 15):
    """通过 WebSocket 持续推送相机 JPEG 帧"""
    interval = 1.0 / max_fps
    try:
        while True:
            frame = camera_manager.grab_frame()
            if frame is not None:
                _, jpeg = cv2.imencode('.jpg', frame,
                                       [cv2.IMWRITE_JPEG_QUALITY, quality])
                await websocket.send_bytes(jpeg.tobytes())
            await asyncio.sleep(interval)
    except Exception:
        pass
