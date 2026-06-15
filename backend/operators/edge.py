"""边缘检测算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class CannyEdgeOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="canny_edge", label="Canny 边缘检测", category="边缘检测",
            description="Canny 算法边缘提取",
            params=[
                OperatorParam("low", "低阈值", "int", 50, min=0, max=255),
                OperatorParam("high", "高阈值", "int", 150, min=0, max=255),
                OperatorParam("aperture", "Sobel孔径", "select", "3",
                              options=["3", "5", "7"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.Canny(image, self.get_param("low", 50), self.get_param("high", 150),
                         apertureSize=int(self.get_param("aperture", "3")))


@register
class SobelEdgeOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="sobel_edge", label="Sobel 边缘检测", category="边缘检测",
            description="Sobel 算子梯度边缘",
            params=[
                OperatorParam("dx", "X方向阶数", "int", 1, min=0, max=2),
                OperatorParam("dy", "Y方向阶数", "int", 1, min=0, max=2),
                OperatorParam("ksize", "核大小", "select", "3", options=["1", "3", "5", "7"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        result = cv2.Sobel(image, cv2.CV_64F, self.get_param("dx", 1), self.get_param("dy", 1),
                           ksize=int(self.get_param("ksize", "3")))
        return cv2.convertScaleAbs(result)


@register
class LaplacianEdgeOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="laplacian_edge", label="Laplacian 边缘", category="边缘检测",
            description="拉普拉斯算子边缘检测",
            params=[OperatorParam("ksize", "核大小", "select", "3", options=["1", "3", "5", "7"])],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        result = cv2.Laplacian(image, cv2.CV_64F, ksize=int(self.get_param("ksize", "3")))
        return cv2.convertScaleAbs(result)
