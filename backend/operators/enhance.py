"""图像增强算子 — 锐化/CLAHE/伽马校正"""
import cv2
import numpy as np
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register


@register
class SharpenOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="sharpen", label="锐化", category="增强",
            description="图像锐化，增强边缘和细节",
            params=[
                OperatorParam("strength", "强度", "float", 1.0, min=0.1, max=5.0, step=0.1),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        strength = self.get_param("strength", 1.0)
        kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]], dtype=np.float32)
        kernel = kernel * strength + np.eye(3, dtype=np.float32) * (1 - max(strength - 1, 0))
        return cv2.filter2D(image, -1, kernel)


@register
class UnsharpMaskOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="unsharp_mask", label="USM 锐化", category="增强",
            description="Unsharp Mask 锐化，效果更自然",
            params=[
                OperatorParam("sigma", "高斯Sigma", "float", 1.0, min=0.1, max=10.0, step=0.1),
                OperatorParam("amount", "强度", "float", 1.0, min=0.1, max=5.0, step=0.1),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        sigma = self.get_param("sigma", 1.0)
        amount = self.get_param("amount", 1.0)
        blurred = cv2.GaussianBlur(image, (0, 0), sigma)
        return cv2.addWeighted(image, 1.0 + amount, blurred, -amount, 0)


@register
class CLAHEOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="clahe", label="CLAHE 均衡化", category="增强",
            description="自适应直方图均衡化，增强局部对比度",
            params=[
                OperatorParam("clip_limit", "裁剪限制", "float", 2.0, min=0.1, max=10.0, step=0.1),
                OperatorParam("tile_size", "网格大小", "int", 8, min=2, max=64),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        if len(image.shape) == 3:
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=self.get_param("clip_limit", 2.0),
                                    tileGridSize=(self.get_param("tile_size", 8),
                                                  self.get_param("tile_size", 8)))
            l_eq = clahe.apply(l)
            return cv2.cvtColor(cv2.merge([l_eq, a, b]), cv2.COLOR_LAB2BGR)
        else:
            clahe = cv2.createCLAHE(clipLimit=self.get_param("clip_limit", 2.0),
                                    tileGridSize=(self.get_param("tile_size", 8),
                                                  self.get_param("tile_size", 8)))
            return clahe.apply(image)


@register
class GammaCorrectionOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="gamma_correction", label="伽马校正", category="增强",
            description="伽马校正，调整图像整体亮度",
            params=[
                OperatorParam("gamma", "伽马值", "float", 1.0, min=0.1, max=5.0, step=0.1),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        gamma = self.get_param("gamma", 1.0)
        table = np.array([((i / 255.0) ** (1.0 / gamma)) * 255 for i in range(256)]).astype(np.uint8)
        return cv2.LUT(image, table)


@register
class DenoiseOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="denoise", label="非局部去噪", category="增强",
            description="Non-Local Means 去噪，保留细节的同时去除噪声",
            params=[
                OperatorParam("h", "滤波强度", "float", 10.0, min=1.0, max=50.0, step=0.5),
                OperatorParam("template_size", "模板大小", "int", 7, min=3, max=21, step=2),
                OperatorParam("search_size", "搜索窗口", "int", 21, min=3, max=51, step=2),
            ],
        )

    def process(self, image: np.ndarray, **kwargs) -> np.ndarray:
        h = self.get_param("h", 10.0)
        ts = self.get_param("template_size", 7)
        ss = self.get_param("search_size", 21)
        if len(image.shape) == 3:
            return cv2.fastNlMeansDenoisingColored(image, None, h, h, ts, ss)
        else:
            return cv2.fastNlMeansDenoising(image, None, h, ts, ss)
