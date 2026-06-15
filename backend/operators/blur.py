"""滤波算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class GaussianBlurOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="gaussian_blur", label="高斯滤波", category="滤波",
            description="高斯核平滑，减少噪声",
            params=[
                OperatorParam("ksize", "核大小", "int", 5, min=1, max=31, step=2),
                OperatorParam("sigma", "标准差", "float", 0.0, min=0.0, max=10.0, step=0.1),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        k = self.get_param("ksize", 5)
        if k % 2 == 0: k += 1
        return cv2.GaussianBlur(image, (k, k), sigmaX=self.get_param("sigma", 0.0))


@register
class MedianBlurOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="median_blur", label="中值滤波", category="滤波",
            description="中值滤波，对椒盐噪声效果好",
            params=[OperatorParam("ksize", "核大小", "int", 5, min=1, max=31, step=2)],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        k = self.get_param("ksize", 5)
        if k % 2 == 0: k += 1
        return cv2.medianBlur(image, k)


@register
class MeanBlurOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="mean_blur", label="均值滤波", category="滤波",
            description="均值平滑",
            params=[OperatorParam("ksize", "核大小", "int", 5, min=1, max=31, step=2)],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        k = self.get_param("ksize", 5)
        if k % 2 == 0: k += 1
        return cv2.blur(image, (k, k))


@register
class BilateralFilterOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="bilateral_filter", label="双边滤波", category="滤波",
            description="保边去噪",
            params=[
                OperatorParam("d", "直径", "int", 9, min=1, max=30),
                OperatorParam("sigma_color", "颜色Sigma", "float", 75, min=1, max=200),
                OperatorParam("sigma_space", "空间Sigma", "float", 75, min=1, max=200),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        return cv2.bilateralFilter(image, self.get_param("d", 9),
                                   self.get_param("sigma_color", 75),
                                   self.get_param("sigma_space", 75))
