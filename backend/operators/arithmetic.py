"""算术运算算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class BrightnessContrastOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="brightness_contrast", label="亮度/对比度", category="运算",
            description="调整亮度和对比度",
            params=[
                OperatorParam("alpha", "对比度", "float", 1.0, min=0.0, max=5.0, step=0.1),
                OperatorParam("beta", "亮度", "int", 0, min=-100, max=100),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        return cv2.convertScaleAbs(image, alpha=self.get_param("alpha", 1.0),
                                   beta=self.get_param("beta", 0))


@register
class InvertOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(name="invert", label="反相", category="运算",
                           description="颜色反转")

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        return cv2.bitwise_not(image)


@register
class EqualizeHistOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(name="equalize_hist", label="直方图均衡化", category="运算",
                           description="增强图像对比度")

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        return cv2.equalizeHist(image)
