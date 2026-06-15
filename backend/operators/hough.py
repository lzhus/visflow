"""霍夫变换算子"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class HoughLinesOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="hough_lines", label="霍夫直线检测", category="特征检测",
            description="HoughLinesP 检测直线",
            params=[
                OperatorParam("rho", "距离分辨率", "float", 1.0, min=0.1, max=5, step=0.1),
                OperatorParam("theta", "角度分辨率(度)", "float", 1.0, min=0.1, max=10, step=0.1),
                OperatorParam("threshold", "投票阈值", "int", 100, min=1, max=500),
                OperatorParam("min_len", "最小线段长度", "int", 50, min=1, max=1000),
                OperatorParam("max_gap", "最大间隙", "int", 10, min=0, max=100),
                OperatorParam("color", "线条颜色", "select", "red",
                              options=["red", "green", "blue", "yellow", "cyan", "white"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        edges = cv2.Canny(gray, 50, 150)
        theta = self.get_param("theta", 1.0) * np.pi / 180.0
        lines = cv2.HoughLinesP(edges, self.get_param("rho", 1.0), theta,
                                self.get_param("threshold", 100),
                                minLineLength=self.get_param("min_len", 50),
                                maxLineGap=self.get_param("max_gap", 10))
        if len(image.shape) == 2:
            result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()
        colors = {"red": (0, 0, 255), "green": (0, 255, 0), "blue": (255, 0, 0),
                  "yellow": (0, 255, 255), "cyan": (255, 255, 0), "white": (255, 255, 255)}
        c = colors.get(self.get_param("color", "red"), (0, 0, 255))
        if lines is not None:
            for x1, y1, x2, y2 in lines[:, 0]:
                cv2.line(result, (x1, y1), (x2, y2), c, 2)
        return result


@register
class HoughCirclesOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="hough_circles", label="霍夫圆检测", category="特征检测",
            description="HoughCircles 检测圆形",
            params=[
                OperatorParam("dp", "累加器分辨率", "float", 1.2, min=1.0, max=3.0, step=0.1),
                OperatorParam("min_dist", "圆心最小距离", "int", 50, min=1, max=500),
                OperatorParam("param1", "Canny高阈值", "int", 100, min=1, max=300),
                OperatorParam("param2", "圆心投票阈值", "int", 30, min=1, max=200),
                OperatorParam("min_r", "最小半径", "int", 10, min=1, max=500),
                OperatorParam("max_r", "最大半径", "int", 200, min=1, max=2000),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT,
                                   dp=self.get_param("dp", 1.2),
                                   minDist=self.get_param("min_dist", 50),
                                   param1=self.get_param("param1", 100),
                                   param2=self.get_param("param2", 30),
                                   minRadius=self.get_param("min_r", 10),
                                   maxRadius=self.get_param("max_r", 200))
        if len(image.shape) == 2:
            result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()
        if circles is not None:
            circles = np.uint16(np.around(circles))
            for x, y, r in circles[0, :]:
                cv2.circle(result, (x, y), r, (0, 255, 0), 2)
                cv2.circle(result, (x, y), 2, (0, 0, 255), 3)
        return result
