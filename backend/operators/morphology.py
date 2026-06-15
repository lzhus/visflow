"""形态学算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


def _kernel(shape_str, size):
    shapes = {"rect": cv2.MORPH_RECT, "ellipse": cv2.MORPH_ELLIPSE, "cross": cv2.MORPH_CROSS}
    return cv2.getStructuringElement(shapes.get(shape_str, cv2.MORPH_RECT), (size, size))


@register
class ErodeOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="erode", label="腐蚀", category="形态学",
            description="腐蚀操作，消除细小噪点",
            params=[
                OperatorParam("kernel_size", "核大小", "int", 3, min=1, max=21, step=2),
                OperatorParam("kernel_shape", "核形状", "select", "rect",
                              options=["rect", "ellipse", "cross"]),
                OperatorParam("iterations", "迭代次数", "int", 1, min=1, max=10),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        k = _kernel(self.get_param("kernel_shape", "rect"), self.get_param("kernel_size", 3))
        return cv2.erode(image, k, iterations=self.get_param("iterations", 1))


@register
class DilateOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="dilate", label="膨胀", category="形态学",
            description="膨胀操作，填充孔洞",
            params=[
                OperatorParam("kernel_size", "核大小", "int", 3, min=1, max=21, step=2),
                OperatorParam("kernel_shape", "核形状", "select", "rect",
                              options=["rect", "ellipse", "cross"]),
                OperatorParam("iterations", "迭代次数", "int", 1, min=1, max=10),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        k = _kernel(self.get_param("kernel_shape", "rect"), self.get_param("kernel_size", 3))
        return cv2.dilate(image, k, iterations=self.get_param("iterations", 1))


@register
class MorphOpenOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="morph_open", label="开运算", category="形态学",
            description="先腐蚀后膨胀，去除小噪点",
            params=[
                OperatorParam("kernel_size", "核大小", "int", 3, min=1, max=21, step=2),
                OperatorParam("kernel_shape", "核形状", "select", "rect",
                              options=["rect", "ellipse", "cross"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        k = _kernel(self.get_param("kernel_shape", "rect"), self.get_param("kernel_size", 3))
        return cv2.morphologyEx(image, cv2.MORPH_OPEN, k)


@register
class MorphCloseOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="morph_close", label="闭运算", category="形态学",
            description="先膨胀后腐蚀，填充小孔洞",
            params=[
                OperatorParam("kernel_size", "核大小", "int", 3, min=1, max=21, step=2),
                OperatorParam("kernel_shape", "核形状", "select", "rect",
                              options=["rect", "ellipse", "cross"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        k = _kernel(self.get_param("kernel_shape", "rect"), self.get_param("kernel_size", 3))
        return cv2.morphologyEx(image, cv2.MORPH_CLOSE, k)


@register
class MorphGradientOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="morph_gradient", label="形态学梯度", category="形态学",
            description="膨胀 - 腐蚀，提取轮廓",
            params=[
                OperatorParam("kernel_size", "核大小", "int", 3, min=1, max=21, step=2),
                OperatorParam("kernel_shape", "核形状", "select", "rect",
                              options=["rect", "ellipse", "cross"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        k = _kernel(self.get_param("kernel_shape", "rect"), self.get_param("kernel_size", 3))
        return cv2.morphologyEx(image, cv2.MORPH_GRADIENT, k)
