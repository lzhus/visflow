"""特征检测算子 — 角点/模板匹配"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class HarrisCornerOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="harris_corner", label="Harris 角点检测", category="特征检测",
            description="Harris 角点检测算法",
            params=[
                OperatorParam("block_size", "邻域大小", "int", 2, min=2, max=10),
                OperatorParam("ksize", "Sobel孔径", "int", 3, min=1, max=7, step=2),
                OperatorParam("k", "Harris 自由参数", "float", 0.04, min=0.01, max=0.2, step=0.01),
                OperatorParam("thresh", "响应阈值", "float", 0.01, min=0.001, max=0.2, step=0.001),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        gray = np.float32(gray)
        dst = cv2.cornerHarris(gray, self.get_param("block_size", 2),
                               self.get_param("ksize", 3), self.get_param("k", 0.04))
        if len(image.shape) == 2:
            result = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()
        result[dst > self.get_param("thresh", 0.01) * dst.max()] = [0, 0, 255]
        return result


@register
class ShiTomasiCornerOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="shi_tomasi", label="Shi-Tomasi 角点", category="特征检测",
            description="Shi-Tomasi 角点检测 (goodFeaturesToTrack)",
            params=[
                OperatorParam("max_corners", "最大角点数", "int", 100, min=1, max=500),
                OperatorParam("quality", "质量阈值", "float", 0.01, min=0.001, max=0.5, step=0.001),
                OperatorParam("min_dist", "最小间距", "int", 10, min=1, max=100),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        else:
            gray = image
        corners = cv2.goodFeaturesToTrack(gray, self.get_param("max_corners", 100),
                                          self.get_param("quality", 0.01),
                                          self.get_param("min_dist", 10))
        if len(image.shape) == 2:
            result = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
        else:
            result = image.copy()
        if corners is not None:
            corners = np.int32(corners)
            for c in corners:
                x, y = c.ravel()
                cv2.circle(result, (x, y), 5, (0, 255, 0), -1)
        return result


@register
class TemplateMatchOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="template_match", label="模板匹配", category="特征检测",
            description="在图像中匹配模板区域（需 ROI 设置模板位置）",
            params=[
                OperatorParam("method", "匹配方法", "select", "ccoeff_normed",
                              options=["ccoeff", "ccoeff_normed", "ccorr", "ccorr_normed",
                                       "sqdiff", "sqdiff_normed"]),
                OperatorParam("thresh", "匹配阈值", "float", 0.8, min=0.0, max=1.0, step=0.01),
                OperatorParam("color", "框颜色", "select", "red",
                              options=["red", "green", "blue", "yellow"]),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        # 模板匹配需要 ROI 参数来指定模板区域
        roi = self.get_param("roi", {})
        if not roi or not roi.get("enabled") or roi.get("w", 0) < 10:
            return image  # 无有效 ROI

        if len(image.shape) == 3:
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            result = image.copy()
        else:
            gray = image
            result = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)

        x, y, w, h = roi["x"], roi["y"], roi["w"], roi["h"]
        h_img, w_img = gray.shape[:2]
        x, y = max(0, x), max(0, y)
        w, h = min(w, w_img - x), min(h, h_img - y)
        template = gray[y:y+h, x:x+w]

        methods = {
            "ccoeff": cv2.TM_CCOEFF, "ccoeff_normed": cv2.TM_CCOEFF_NORMED,
            "ccorr": cv2.TM_CCORR, "ccorr_normed": cv2.TM_CCORR_NORMED,
            "sqdiff": cv2.TM_SQDIFF, "sqdiff_normed": cv2.TM_SQDIFF_NORMED,
        }
        method = methods.get(self.get_param("method", "ccoeff_normed"), cv2.TM_CCOEFF_NORMED)
        match = cv2.matchTemplate(gray, template, method)
        thresh = self.get_param("thresh", 0.8)
        colors = {"red": (0, 0, 255), "green": (0, 255, 0),
                  "blue": (255, 0, 0), "yellow": (0, 255, 255)}
        c = colors.get(self.get_param("color", "red"), (0, 0, 255))

        if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
            loc = np.where(match <= 1 - thresh)
        else:
            loc = np.where(match >= thresh)

        for pt in zip(*loc[::-1]):
            cv2.rectangle(result, pt, (pt[0] + w, pt[1] + h), c, 2)

        return result
