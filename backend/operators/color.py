"""颜色空间转换算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class BGR2GrayOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(name="bgr2gray", label="BGR→灰度", category="颜色",
                           description="彩色图转灰度图")

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 2:
            return image
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


@register
class BGR2HSVOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(name="bgr2hsv", label="BGR→HSV", category="颜色",
                           description="转换到 HSV 色彩空间")

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 2:
            return cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        return cv2.cvtColor(image, cv2.COLOR_BGR2HSV)


@register
class InRangeOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="in_range", label="颜色范围提取", category="颜色",
            description="提取指定颜色范围内的区域（需先转为 HSV）",
            params=[
                OperatorParam("h_low", "H 低", "int", 0, min=0, max=179),
                OperatorParam("h_high", "H 高", "int", 179, min=0, max=179),
                OperatorParam("s_low", "S 低", "int", 0, min=0, max=255),
                OperatorParam("s_high", "S 高", "int", 255, min=0, max=255),
                OperatorParam("v_low", "V 低", "int", 0, min=0, max=255),
                OperatorParam("v_high", "V 高", "int", 255, min=0, max=255),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        lower = np.array([self.get_param("h_low", 0), self.get_param("s_low", 0),
                          self.get_param("v_low", 0)], dtype=np.uint8)
        upper = np.array([self.get_param("h_high", 179), self.get_param("s_high", 255),
                          self.get_param("v_high", 255)], dtype=np.uint8)
        return cv2.inRange(image, lower, upper)


@register
class ChannelSplitOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="channel_split", label="通道分离", category="颜色",
            description="提取 B/G/R 或 H/S/V 单个通道",
            params=[OperatorParam("channel", "通道", "select", "0", options=["0", "1", "2"])],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 2:
            return image
        ch = int(self.get_param("channel", "0"))
        return image[:, :, ch]
