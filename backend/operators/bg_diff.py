"""背景减除 & 图像差分算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class BackgroundSubtractorMOG2Operator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="bg_subtract_mog2", label="MOG2 背景减除", category="差分/背景",
            description="MOG2 自适应背景建模，提取前景运动目标",
            params=[
                OperatorParam("history", "历史帧数", "int", 500, min=10, max=2000),
                OperatorParam("var_thresh", "方差阈值", "float", 16.0, min=1.0, max=100),
                OperatorParam("detect_shadows", "检测阴影", "bool", True),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        history = self.get_param("history", 500)
        var_thresh = self.get_param("var_thresh", 16.0)
        shadows = self.get_param("detect_shadows", True)

        # 使用类级别的持久化背景模型
        if not hasattr(self.__class__, '_mog2'):
            self.__class__._mog2 = cv2.createBackgroundSubtractorMOG2(
                history=history, varThreshold=var_thresh, detectShadows=shadows)

        fg = self.__class__._mog2.apply(image)
        return fg


@register
class BackgroundSubtractorKNNOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="bg_subtract_knn", label="KNN 背景减除", category="差分/背景",
            description="KNN 背景建模，提取前景运动目标",
            params=[
                OperatorParam("history", "历史帧数", "int", 500, min=10, max=2000),
                OperatorParam("dist2_thresh", "距离阈值", "float", 400.0, min=100, max=2000),
                OperatorParam("detect_shadows", "检测阴影", "bool", True),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        history = self.get_param("history", 500)
        dist2 = self.get_param("dist2_thresh", 400.0)
        shadows = self.get_param("detect_shadows", True)

        if not hasattr(self.__class__, '_knn'):
            self.__class__._knn = cv2.createBackgroundSubtractorKNN(
                history=history, dist2Threshold=dist2, detectShadows=shadows)

        fg = self.__class__._knn.apply(image)
        return fg


@register
class AbsDiffOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="absdiff", label="帧差法", category="差分/背景",
            description="绝对值差分 — 用前一个节点的输出作为参考帧，计算差异",
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        # 单输入模式：用自身与自身的模糊版本做差（边缘增强）
        blurred = cv2.GaussianBlur(image, (21, 21), 0)
        return cv2.absdiff(image, blurred)


@register
class BitwiseOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="bitwise", label="位运算", category="差分/背景",
            description="位运算（NOT/AND/OR/XOR），对二值图操作",
            params=[
                OperatorParam("operation", "运算", "select", "not",
                              options=["not", "and", "or", "xor"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        op = self.get_param("operation", "not")
        if len(image.shape) == 3 and op != "not":
            image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        if op == "not":
            return cv2.bitwise_not(image)
        else:
            # 对于 and/or/xor，创建掩码区域
            mask = np.zeros_like(image)
            h, w = image.shape[:2]
            cv2.rectangle(mask, (w//4, h//4), (3*w//4, 3*h//4), 255, -1)
            if op == "and":
                return cv2.bitwise_and(image, mask)
            elif op == "or":
                return cv2.bitwise_or(image, mask)
            else:
                return cv2.bitwise_xor(image, mask)


@register
class DistanceTransformOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="distance_transform", label="距离变换", category="差分/背景",
            description="计算二值图中每个像素到最近零像素的距离",
            params=[
                OperatorParam("dist_type", "距离类型", "select", "L2",
                              options=["L1", "L2", "C"]),
                OperatorParam("mask_size", "掩码大小", "select", "3",
                              options=["0", "3", "5"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

        dist_types = {"L1": cv2.DIST_L1, "L2": cv2.DIST_L2, "C": cv2.DIST_C}
        dt = dist_types.get(self.get_param("dist_type", "L2"), cv2.DIST_L2)
        ms = int(self.get_param("mask_size", "3"))

        dist = cv2.distanceTransform(binary, dt, ms)
        cv2.normalize(dist, dist, 0, 255, cv2.NORM_MINMAX)
        return dist.astype(np.uint8)
