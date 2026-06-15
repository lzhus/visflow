"""测量算子 — 面积/周长/圆度/灰度统计"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class FindContoursOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="find_contours", label="轮廓查找", category="测量",
            description="查找二值图中的轮廓并绘制",
            params=[
                OperatorParam("min_area", "最小面积", "int", 100, min=0, max=100000),
                OperatorParam("draw_mode", "绘制模式", "select", "all",
                              options=["all", "largest", "bbox"]),
                OperatorParam("color_r", "颜色R", "int", 0, min=0, max=255),
                OperatorParam("color_g", "颜色G", "int", 255, min=0, max=255),
                OperatorParam("color_b", "颜色B", "int", 0, min=0, max=255),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        # 确保是二值图
        if gray.dtype != np.uint8 or np.max(gray) > 1:
            _, gray = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)

        contours, _ = cv2.findContours(gray, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        min_a = self.get_param("min_area", 100)

        if len(image.shape) == 2:
            result = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()

        color = (self.get_param("color_b", 0), self.get_param("color_g", 255),
                 self.get_param("color_r", 0))
        mode = self.get_param("draw_mode", "all")

        valid = [c for c in contours if cv2.contourArea(c) >= min_a]
        if not valid:
            return result

        if mode == "bbox":
            for c in valid:
                x, y, w, h = cv2.boundingRect(c)
                cv2.rectangle(result, (x, y), (x + w, y + h), color, 2)
        elif mode == "largest":
            largest = max(valid, key=cv2.contourArea)
            cv2.drawContours(result, [largest], -1, color, 2)
        else:
            cv2.drawContours(result, valid, -1, color, 2)

        return result


@register
class BlobAnalyzeOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="blob_analyze", label="斑点分析", category="测量",
            description="统计二值图中斑点的数量、面积等信息（输出标注图）",
            params=[OperatorParam("min_area", "最小面积", "int", 100, min=0, max=100000)],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image.copy()
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY)
        contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        min_a = self.get_param("min_area", 100)

        if len(image.shape) == 2:
            result = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()

        for i, c in enumerate(contours):
            area = cv2.contourArea(c)
            if area < min_a:
                continue
            x, y, w, h = cv2.boundingRect(c)
            cv2.rectangle(result, (x, y), (x + w, y + h), (0, 255, 0), 1)
            cv2.putText(result, f"#{i} A:{int(area)}", (x, y - 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 255, 0), 1)
        return result


@register
class HistogramOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="histogram", label="灰度直方图", category="测量",
            description="生成灰度直方图图像",
            params=[OperatorParam("bins", "Bins", "int", 256, min=8, max=512)],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        bins = self.get_param("bins", 256)
        hist = cv2.calcHist([gray], [0], None, [bins], [0, 256])
        # 绘制直方图
        h, w = 300, 512
        hist_img = np.full((h, w, 3), 255, dtype=np.uint8)
        cv2.normalize(hist, hist, 0, h - 20, cv2.NORM_MINMAX)
        bin_w = int(w / bins)
        for i in range(bins):
            cv2.rectangle(hist_img, (i * bin_w, h - 10),
                          ((i + 1) * bin_w, h - 10 - int(hist[i])), (50, 50, 50), -1)
        cv2.putText(hist_img, f"Histogram ({bins} bins)", (10, 20),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
        return hist_img
