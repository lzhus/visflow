"""几何变换算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class ResizeOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="resize", label="缩放", category="变换",
            description="调整图像尺寸",
            params=[
                OperatorParam("width", "宽度", "int", 640, min=1, max=4096),
                OperatorParam("height", "高度", "int", 480, min=1, max=4096),
                OperatorParam("interpolation", "插值方法", "select", "linear",
                              options=["nearest", "linear", "cubic", "area", "lanczos"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        interps = {"nearest": cv2.INTER_NEAREST, "linear": cv2.INTER_LINEAR,
                   "cubic": cv2.INTER_CUBIC, "area": cv2.INTER_AREA,
                   "lanczos": cv2.INTER_LANCZOS4}
        return cv2.resize(image, (self.get_param("width", 640), self.get_param("height", 480)),
                          interpolation=interps.get(self.get_param("interpolation", "linear"),
                                                    cv2.INTER_LINEAR))


@register
class RotateOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="rotate", label="旋转", category="变换",
            description="旋转图像",
            params=[OperatorParam("angle", "角度", "float", 0.0, min=-360, max=360, step=1)],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        h, w = image.shape[:2]
        m = cv2.getRotationMatrix2D((w / 2, h / 2), self.get_param("angle", 0), 1.0)
        return cv2.warpAffine(image, m, (w, h))


@register
class FlipOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="flip", label="翻转", category="变换",
            description="水平/垂直翻转",
            params=[OperatorParam("mode", "方向", "select", "horizontal",
                                  options=["horizontal", "vertical", "both"])],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        modes = {"horizontal": 1, "vertical": 0, "both": -1}
        return cv2.flip(image, modes[self.get_param("mode", "horizontal")])


@register
class CropOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="crop", label="裁剪", category="变换",
            description="裁切矩形区域",
            params=[
                OperatorParam("x", "X", "int", 0, min=0),
                OperatorParam("y", "Y", "int", 0, min=0),
                OperatorParam("w", "宽度", "int", 100, min=1),
                OperatorParam("h", "高度", "int", 100, min=1),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        x, y = self.get_param("x", 0), self.get_param("y", 0)
        w, h = self.get_param("w", 100), self.get_param("h", 100)
        h_img, w_img = image.shape[:2]
        return image[max(0, y):min(h_img, y + h), max(0, x):min(w_img, x + w)]
