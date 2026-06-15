"""逻辑/流程控制算子 — 条件判断、分支、循环"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class ConditionBlobCountOperator(BaseOperator):
    """按斑点数量判断 OK/NG — 输出标注图"""
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="condition_blob_count", label="条件: 斑点计数", category="逻辑/流程",
            description="根据二值图中斑点数量判断 OK/NG，超出范围则标红",
            params=[
                OperatorParam("min_count", "最少数量", "int", 1, min=0, max=1000),
                OperatorParam("max_count", "最多数量", "int", 100, min=0, max=10000),
                OperatorParam("ok_color", "OK颜色", "select", "green",
                              options=["green", "blue", "white"]),
                OperatorParam("ng_color", "NG颜色", "select", "red",
                              options=["red", "orange", "yellow"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        count = len(contours)
        min_c = self.get_param("min_count", 1)
        max_c = self.get_param("max_count", 100)
        ok = min_c <= count <= max_c

        colors = {"green": (0, 255, 0), "blue": (255, 0, 0), "white": (255, 255, 255),
                  "red": (0, 0, 255), "orange": (0, 165, 255), "yellow": (0, 255, 255)}
        c = colors.get(self.get_param("ok_color" if ok else "ng_color", "green" if ok else "red"),
                       (0, 255, 0) if ok else (0, 0, 255))

        if len(image.shape) == 2:
            result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()

        status = "OK" if ok else "NG"
        cv2.putText(result, f"{status} 斑点:{count}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, c, 2)
        cv2.putText(result, f"范围:[{min_c}, {max_c}]", (10, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, c, 1)
        return result


@register
class ConditionAreaOperator(BaseOperator):
    """按面积判断"""
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="condition_area", label="条件: 面积判断", category="逻辑/流程",
            description="根据二值图中白色区域占比判断 OK/NG",
            params=[
                OperatorParam("min_pct", "最小占比%", "float", 1.0, min=0.0, max=100.0),
                OperatorParam("max_pct", "最大占比%", "float", 99.0, min=0.0, max=100.0),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        total = gray.size
        white = cv2.countNonZero(cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)[1])
        pct = white / total * 100
        min_p = self.get_param("min_pct", 1.0)
        max_p = self.get_param("max_pct", 99.0)
        ok = min_p <= pct <= max_p

        if len(image.shape) == 2:
            result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()

        status = "OK" if ok else "NG"
        color = (0, 255, 0) if ok else (0, 0, 255)
        cv2.putText(result, f"{status} 面积:{pct:.1f}%", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        return result


@register
class ConditionMeanBrightnessOperator(BaseOperator):
    """按平均亮度判断"""
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="condition_brightness", label="条件: 亮度判断", category="逻辑/流程",
            description="根据图像平均灰度值判断 OK/NG",
            params=[
                OperatorParam("min_val", "最小灰度", "int", 50, min=0, max=255),
                OperatorParam("max_val", "最大灰度", "int", 200, min=0, max=255),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        mean_val = gray.mean()
        min_v = self.get_param("min_val", 50)
        max_v = self.get_param("max_val", 200)
        ok = min_v <= mean_val <= max_v

        if len(image.shape) == 2:
            result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()

        status = "OK" if ok else "NG"
        color = (0, 255, 0) if ok else (0, 0, 255)
        cv2.putText(result, f"{status} 均值:{mean_val:.0f}", (10, 30),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        return result


@register
class ImageStackOperator(BaseOperator):
    """拼接原图和处理结果做对比"""
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="image_stack", label="对比: 原图+结果", category="逻辑/流程",
            description="将输入图像与处理结果水平拼接对比",
            params=[
                OperatorParam("direction", "方向", "select", "h",
                              options=["h", "v"]),
                OperatorParam("label_top", "上方标签", "bool", True),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        # 这个算子在流水线中需要特殊处理 — 需要获取原始输入
        # 这里做简化版：输出原样返回（实际对比在流水线引擎中处理）
        h, w = image.shape[:2]
        if len(image.shape) == 2:
            canvas = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            canvas = image

        if self.get_param("label_top", True):
            cv2.putText(canvas, "Result", (10, 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        return canvas


@register
class TextOverlayOperator(BaseOperator):
    """在图像上叠加文字信息"""
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="text_overlay", label="文字叠加", category="逻辑/流程",
            description="在图像上叠加自定义文字（用于标注批次/时间等）",
            params=[
                OperatorParam("text", "文字内容", "text", "VisFlow"),
                OperatorParam("x", "X位置", "int", 10, min=0, max=4000),
                OperatorParam("y", "Y位置", "int", 30, min=0, max=4000),
                OperatorParam("size", "字号", "float", 0.7, min=0.3, max=5.0, step=0.1),
                OperatorParam("color", "颜色", "select", "white",
                              options=["white", "red", "green", "blue", "yellow", "black"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 2:
            result = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()
        colors = {"white": (255, 255, 255), "red": (0, 0, 255), "green": (0, 255, 0),
                  "blue": (255, 0, 0), "yellow": (0, 255, 255), "black": (0, 0, 0)}
        c = colors.get(self.get_param("color", "white"), (255, 255, 255))
        cv2.putText(result, self.get_param("text", "VisFlow"),
                    (self.get_param("x", 10), self.get_param("y", 30)),
                    cv2.FONT_HERSHEY_SIMPLEX, self.get_param("size", 0.7), c, 2)
        return result
