"""二值化算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class BinaryThresholdOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="binary_threshold", label="固定阈值二值化", category="二值化",
            description="固定阈值分割",
            params=[
                OperatorParam("thresh", "阈值", "int", 127, min=0, max=255),
                OperatorParam("maxval", "最大值", "int", 255, min=0, max=255),
                OperatorParam("method", "方法", "select", "binary",
                              options=["binary", "binary_inv", "trunc", "tozero", "tozero_inv"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        methods = {"binary": cv2.THRESH_BINARY, "binary_inv": cv2.THRESH_BINARY_INV,
                   "trunc": cv2.THRESH_TRUNC, "tozero": cv2.THRESH_TOZERO,
                   "tozero_inv": cv2.THRESH_TOZERO_INV}
        _, result = cv2.threshold(image, self.get_param("thresh", 127),
                                  self.get_param("maxval", 255),
                                  methods.get(self.get_param("method", "binary"), cv2.THRESH_BINARY))
        return result


@register
class AdaptiveThresholdOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="adaptive_threshold", label="自适应二值化", category="二值化",
            description="局部自适应阈值",
            params=[
                OperatorParam("maxval", "最大值", "int", 255, min=0, max=255),
                OperatorParam("block_size", "块大小", "int", 11, min=3, max=99, step=2),
                OperatorParam("c", "常数C", "int", 2, min=-50, max=50),
                OperatorParam("method", "方法", "select", "gaussian",
                              options=["mean", "gaussian"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        bs = self.get_param("block_size", 11)
        if bs % 2 == 0: bs += 1
        m = {"mean": cv2.ADAPTIVE_THRESH_MEAN_C, "gaussian": cv2.ADAPTIVE_THRESH_GAUSSIAN_C}
        return cv2.adaptiveThreshold(image, self.get_param("maxval", 255),
                                     m.get(self.get_param("method", "gaussian"),
                                           cv2.ADAPTIVE_THRESH_GAUSSIAN_C),
                                     cv2.THRESH_BINARY, bs, self.get_param("c", 2))


@register
class OtsuThresholdOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="otsu_threshold", label="Otsu 二值化", category="二值化",
            description="大津法自动阈值",
            params=[OperatorParam("maxval", "最大值", "int", 255, min=0, max=255)],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, result = cv2.threshold(image, 0, self.get_param("maxval", 255),
                                  cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return result
