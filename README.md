# 🔬 VisFlow — 可视化图像处理流水线

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Vue](https://img.shields.io/badge/vue-3.x-green.svg)](https://vuejs.org/)

**VisFlow** 是一个开源的 Web 端可视化图像处理流水线工具。拖拽算子、连线拼接、设置 ROI，所见即所得地构建图像处理流程。

> 灵感来源：[OpenIVS](https://github.com/dl-cv/OpenIVS) — 
> VisFlow 取其「算子 + 流程拼接」的核心思想，用 Python + Web 技术栈重写，
> 跨平台运行，浏览器即可使用。

<p align="center">
  <img src="docs/screenshot.png" alt="screenshot" width="800" />
</p>

---

## ✨ 特性

- 🎥 **相机采集** — 支持 USB 相机和 RTSP 网络流，WebSocket 实时推流
- 🔧 **27 个内置算子** — 滤波、二值化、形态学、边缘检测、颜色转换、几何变换、运算、测量
- ✏️ **ROI 框选** — 在图像上直接拖拽绘制矩形 ROI，坐标自动绑定到算子
- 🔗 **流程图形化拼接** — Vue Flow 节点编辑器，拖拽创建 → 连线 → 一键运行
- ⚡ **实时预览** — 修改参数后 400ms 自动预览当前节点输出
- 💾 **项目保存** — 所有节点、连线、参数保存为 JSON，随时恢复
- 🌐 **跨平台** — Python 后端 + Web 前端，浏览器访问，Linux/macOS/Windows 均可运行

## 🚀 快速开始

### 环境要求

- Python 3.11+
- Node.js 18+
- （可选）USB 相机 或 RTSP 视频源

### 安装 & 运行

```bash
# 克隆仓库
git clone https://github.com/shenling/visflow.git
cd visflow

# 一键部署
bash deploy.sh
```

浏览器打开 `http://localhost:5180`

### 手动安装

```bash
# 后端
python3 -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt

# 前端
cd frontend
npm install
npm run build
cd ..

# 启动
uvicorn backend.main:app --host 0.0.0.0 --port 5180
```

## 📖 使用指南

### 1. 打开图片或相机

- 点击 **📷 上传** 按钮，选择一张测试图片
- 或点击 **📷 开相机** 连接 USB 相机 / RTSP 流

### 2. 搭建流水线

- 从左侧「算子库」**拖拽算子**到画布
- **连线**：从节点底部拖到另一节点顶部
- 点击节点，在右侧面板**调整参数**

### 3. 设置 ROI

- 选中节点后，点击 **✏️ ROI** 按钮
- 在图像上拖拽绘制矩形区域
- ROI 坐标自动保存到节点参数中

### 4. 运行

- 点击 **▶ 运行**，流水线按拓扑顺序执行
- 点击节点查看中间结果
- 切换「原始」/「结果」/「节点预览」标签对比效果

### 5. 保存 & 加载

- 点击 **💾 保存**，输入项目名称
- 点击 **📂 加载**，从列表中选择已保存的项目

## 📦 内置算子一览

| 分类 | 算子 | 说明 |
|------|------|------|
| 滤波 | 高斯滤波、中值滤波、均值滤波、双边滤波 | 图像平滑去噪 |
| 二值化 | 固定阈值、自适应阈值、Otsu | 灰度分割 |
| 形态学 | 腐蚀、膨胀、开运算、闭运算、形态学梯度 | 噪点去除 / 孔洞填充 |
| 边缘检测 | Canny、Sobel、Laplacian | 边缘提取 |
| 颜色 | BGR→灰度、BGR→HSV、颜色范围提取、通道分离 | 色彩空间操作 |
| 变换 | 缩放、旋转、翻转、裁剪 | 几何变换 |
| 运算 | 亮度/对比度、反相、直方图均衡化 | 像素运算 |
| 测量 | 轮廓查找、斑点分析、灰度直方图 | 特征统计 |

## 🏗 架构

```
┌──────────────────────────────────────────────────┐
│                    浏览器                         │
│  ┌─────────┬──────────────┬──────────────────┐  │
│  │ 算子面板 │  Vue Flow    │  属性面板         │  │
│  │ (拖拽)  │  (节点编辑器) │  (参数/ROI)       │  │
│  ├─────────┴──────────────┴──────────────────┤  │
│  │       ImageViewer + RoiCanvas             │  │
│  └───────────────────────────────────────────┘  │
│         │ HTTP/WS                                │
├─────────┼────────────────────────────────────────┤
│         ▼                                         │
│  ┌──────────────────────────────────────────┐    │
│  │            FastAPI (Python)               │    │
│  │  ┌──────────┬──────────┬───────────────┐ │    │
│  │  │ 相机管理  │ 算子系统  │ 流水线引擎    │ │    │
│  │  │ OpenCV   │ 27 算子  │ DAG 执行      │ │    │
│  │  └──────────┴──────────┴───────────────┘ │    │
│  └──────────────────────────────────────────┘    │
└──────────────────────────────────────────────────┘
```

## 🗂 项目结构

```
visflow/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置
│   ├── models.py            # Pydantic 数据模型
│   ├── roi.py               # ROI 数据结构
│   ├── camera/              # 相机管理 + WebSocket 推流
│   ├── operators/           # 27 个图像处理算子
│   ├── pipeline/            # DAG 图 + 拓扑排序 + 执行引擎
│   └── routes/              # REST API 路由
├── frontend/
│   └── src/
│       ├── components/      # Vue 组件
│       │   ├── pipeline/    # Vue Flow 画布 + 节点
│       │   ├── operators/   # 算子库面板
│       │   ├── viewer/      # 图像显示 + ROI 绘制
│       │   ├── properties/  # 参数编辑面板
│       │   └── layout/      # 布局
│       ├── stores/          # Pinia 状态管理
│       ├── api/             # 后端 API 封装
│       └── types/           # TypeScript 类型
├── data/                    # 项目保存目录
├── deploy.sh                # 一键部署脚本
└── README.md
```

## 🔌 API 文档

启动服务后访问 `http://localhost:5180/docs` 查看 Swagger API 文档。

### 主要端点

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/camera/list` | 枚举可用相机 |
| POST | `/api/camera/open` | 打开相机 |
| WS | `/api/camera/stream` | 实时推流 |
| GET | `/api/operators/categories` | 列出所有算子（按分类） |
| POST | `/api/pipeline/run` | 执行流水线 |
| POST | `/api/pipeline/preview` | 预览单节点 |
| POST | `/api/projects/save` | 保存项目 |
| GET | `/api/projects/load/{name}` | 加载项目 |
| POST | `/api/upload` | 上传图片 |

## 🛠 扩展算子

在 `backend/operators/` 下新建 `.py` 文件，继承 `BaseOperator` 并用 `@register` 装饰器注册：

```python
from .base import BaseOperator, OperatorDef, OperatorParam
from .registry import register

@register
class MyOperator(BaseOperator):
    @classmethod
    def definition(cls) -> OperatorDef:
        return OperatorDef(
            name="my_operator", label="我的算子", category="自定义",
            description="自定义图像处理",
            params=[OperatorParam("threshold", "阈值", "int", 128, min=0, max=255)],
        )

    def process(self, image, **kwargs):
        # 你的处理逻辑
        return result
```

前端无需修改 — 算子系统启动时自动发现所有 `@register` 的算子。

## 📄 License

MIT License

## 🙏 致谢

- [OpenIVS](https://github.com/dl-cv/OpenIVS) — 工业视觉系统参考
- [Vue Flow](https://vueflow.dev/) — 节点编辑器框架
- [OpenCV](https://opencv.org/) — 计算机视觉库
- [FastAPI](https://fastapi.tiangolo.com/) — Web 框架
