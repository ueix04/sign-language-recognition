# AGENTS — 项目约束与开发指南

> 本文件面向 AI Coding Agent 和开发人员，定义项目的**约束条件**、**架构规范**、**运行方式**和**禁止事项**。
> 任何代码生成、修改、重构前，必须阅读并遵守本文档。

---

## 1. 项目一句话定义

用 OpenCV 读取摄像头 → MediaPipe 提取手部关键点 → 轻量 CNN 分类器识别静态手势（字母/数字）→ 本地窗口实时显示结果。**面向低配置 CPU 笔记本，有 NVIDIA GPU 时可自动利用 CUDA 加速。**

---

## 2. 技术栈与环境

### 2.1 必选依赖

| 包 | 用途 | 备注 |
|---|------|------|
| `opencv-python` >= 4.8.0 | 摄像头读取、图像处理、窗口显示 | |
| `mediapipe` >= 0.10.0 | 手部检测 + 21 关键点提取 | 核心功能依赖 |
| `torch` >= 2.0.0 | 加载 .pth 预训练模型 | 推理 CPU 即可，不强制 CUDA；当前环境已配置 CUDA 13.0，有 GPU 时可自动启用 |
| `numpy` >= 1.23.0 | 数值计算、关键点数据处理 | |
| `pandas` >= 1.5.0 | 数据处理（训练脚本） | |
| `PyYAML` >= 6.0.0 | 解析 config.yaml | |

### 2.2 Python 环境

- **Python 版本**: 3.9 ~ 3.11（PRD 建议）；实际使用 3.13.x 也可兼容
- **虚拟环境**: `D:\develop_tools\anaconda3\envs\pytorch`（Anaconda 环境）
- **激活命令**: `conda activate pytorch`
- **GPU**: 可选利用 CUDA 加速，不强制；当前环境已配置 CUDA 13.0，有 NVIDIA GPU 时可自动启用

### 2.3 操作系统

- **Windows 优先开发**
- 尽量兼容 macOS / Linux（路径使用 `pathlib.Path`，避免硬编码分隔符）

---

## 3. 目录结构

```
sign-language-recognition/
├── AGENTS.md               # ← 本文件：项目约束与开发指南
├── PRD.md                  # 产品需求文档
├── PLAN.md                 # 项目规划与进度追踪（实时更新）
├── README.md               # 用户安装运行说明
├── requirements.txt        # Python 依赖
├── config.yaml             # 配置文件（模型路径、阈值、摄像头参数）
├── app.py                  # 主入口（命令解析 + 主循环）
├── src/
│   ├── __init__.py
│   ├── camera.py           # 摄像头封装 CameraStream
│   ├── hand_detector.py    # MediaPipe 手部检测 HandDetector
│   ├── classifier.py       # 分类器 GestureClassifier / MockClassifier
│   ├── visualizer.py       # 画面绘制 Visualizer
│   ├── config_loader.py    # YAML 配置加载
│   └── utils.py            # 工具函数
├── models/                 # 存放 .pth 预训练权重（用户自行放入）
│   ├── CNN_model_alphabet_SIBI.pth
│   └── CNN_model_number_SIBI.pth
├── labels/                 # 类别标签映射 JSON
│   ├── alphabet.json       # 0→A, 1→B, ..., 25→Z
│   └── number.json         # 0→0, 1→1, ..., 9→9
├── scripts/
│   ├── download_models.md  # 模型下载指引
│   ├── test_camera.py      # 摄像头测试脚本
│   ├── collect_landmarks.py #（v0.4）数据采集
│   └── train_classifier.py #（v0.4）训练脚本
└── assets/
    └── demo.gif
```

---

## 4. 运行命令

### 4.1 环境准备

```bash
conda activate pytorch
pip install -r requirements.txt
```

### 4.2 运行实时识别

```bash
# 字母识别模式（默认）
python app.py --mode alphabet --source 0

# 数字识别模式
python app.py --mode number --source 0

# 低分辨率运行（性能优化）
python app.py --mode alphabet --source 0 --width 640 --height 480

# 隐藏手部关键点
python app.py --mode alphabet --no-landmarks
```

### 4.3 独立测试

```bash
# 测试摄像头是否正常
python scripts/test_camera.py

# 测试手部检测（单独运行手部检测模块）
python -m src.hand_detector
```

---

## 5. 编码规范（必须遵守）

### 5.1 Python 代码规范

| 规范 | 要求 |
|------|------|
| **类型标注** | 所有函数参数和返回值必须加类型标注 |
| **路径处理** | 统一使用 `pathlib.Path`，禁止字符串拼接路径 |
| **异常处理** | 每个外部资源操作（摄像头、文件、模型）必须有 try-except |
| **空 catch 禁止** | `catch(e): pass` 严格禁止 |
| **类型压制禁止** | 禁止 `# type: ignore`、`Any` 滥用、强制类型转换掩盖错误 |
| **日志输出** | 使用 `print()` 或标准 logging，关键步骤输出状态信息 |
| **注释** | 关键函数和复杂逻辑必须有简短注释（中文或英文皆可） |
| **import 顺序** | 标准库 → 第三方库 → 本地模块，分组排列 |

### 5.2 模块化原则

- 每个模块**单一职责**（参考 PRD 第 10 节）
- `app.py` 只做**编排**，不做具体实现
- 不要把所有逻辑写在一个文件里
- 模块间通过构造函数注入依赖，不要全局变量

### 5.3 配置优先

- 不要硬编码路径、阈值、参数
- 所有可配置项放入 `config.yaml`
- `config.yaml` 缺失时使用代码内默认值

---

## 6. Git 工作流规范

### 6.1 分支策略

- **单人开发期间**：直接在 `master` / `main` 分支上工作，不创建特性分支
- **多人协作后**：采用 `feature/xxx` → 合并到 `main`

### 6.2 Commit 粒度（重要）

| 粒度 | 频率 | 场景 |
|------|------|------|
| **commit** | **每个独立功能点/模块完成时** | `CameraStream.read()` 实现完就 commit，不要攒多个文件 |
| **push** | **每 3~5 个 commit 或每天结束** | 批量推送，避免过于碎片化 |
| **tag** | **每个版本里程碑** | `v0.1.0`, `v0.2.0`, `v0.3.0` |

### 6.3 Commit 信息格式

```
<type>: <简短描述>
```

| type | 使用场景 |
|------|---------|
| `feat` | 新功能、新模块 |
| `fix` | 修复 bug |
| `refactor` | 重构，不改变外部行为 |
| `docs` | 文档变更（README、AGENTS.md 等） |
| `chore` | 构建、依赖、配置等杂项 |

示例：
```
feat: add CameraStream with configurable resolution
feat: implement HandDetector with MediaPipe integration
fix: handle missing hand landmarks gracefully
refactor: extract landmark normalization to utils
docs: update README with FAQ section
chore: update requirements.txt package versions
```

### 6.4 硬性规则

1. **每个 commit 必须可运行**（语法正确、不直接崩溃）— 禁止 commit 不可运行的中间态
2. **禁止攒 10+ 个文件一次性 commit** — 不好回滚，看不出每步做了什么
3. **模型权重文件（`*.pth`）不进版本控制** — 已在 `.gitignore` 中排除
4. **首次 commit 后立即推送到远程**，避免本地丢失
5. **`PLAN.md` 的进度更新必须作为独立 commit**，不混入代码变更

---

## 7. 模块职责边界

| 模块 | 文件 | 类的职责 | 不允许做的事 |
|------|------|---------|-------------|
| **主入口** | `app.py` | 解析命令行、初始化各模块、主循环、资源释放 | 不包含检测/分类/绘制逻辑 |
| **摄像头** | `src/camera.py` | `CameraStream` — 封装 OpenCV 摄像头读取 | 不负责图像处理、不调用 MediaPipe |
| **手部检测** | `src/hand_detector.py` | `HandDetector` — MediaPipe 推理、关键点提取 | 不负责分类、不处理显示 |
| **分类器** | `src/classifier.py` | `GestureClassifier` / `MockClassifier` — 模型加载、预测 | 不访问摄像头、不处理图像 |
| **可视化** | `src/visualizer.py` | `Visualizer` — 信息绘制、FPS 计算 | 不接触模型、不读取摄像头 |
| **配置加载** | `src/config_loader.py` | 读取 YAML、合并默认值、校验路径 | 不参与业务逻辑 |

---

## 8. 参考项目复用指引

本项目参考 [MonzerDev/Real-Time-Sign-Language-Recognition](https://github.com/MonzerDev/Real-Time-Sign-Language-Recognition)，复用规则如下：

### 8.1 复用内容

| 组件 | 来源 | 复用方式 |
|------|------|---------|
| CNN 模型定义 (`CNNModel.py`) | 参考项目 `CNNModel.py` | 直接复制，适配 9 分类（number）输出 |
| 关键点归一化逻辑 | 参考项目 `realTime.py` 第 80-93 行 | Min-Max 平移归一化（减去各轴最小值） |
| 预训练权重 | 参考项目 Release | 用户自行下载放入 `models/` |

### 8.2 不复用的内容（必须重写）

| 原文件 | 原因 | 替代方案 |
|--------|------|---------|
| `realTime.py` | 单文件大泥球，所有逻辑混杂 | 模块化拆分到 `src/` |
| 硬编码 classes 字典 | 无法切换 alphabet/number | 从 `labels/*.json` 加载 |
| `static_image_mode=True` | 图片模式不适合视频流 | 改为 `static_image_mode=False` |
| 无异常处理 | 崩溃不提示 | 所有路径加 try-except |

---

## 9. 禁止事项（HARD BLOCKS）

### 🔴 代码层面

1. **禁止** 使用 `# type: ignore`、`@ts-ignore` 或任何类型检查压制
2. **禁止** 空 `except` 块或 `except: pass`
3. **禁止** 硬编码 Windows 绝对路径（如 `C:/Users/...`）
4. **禁止** 在 `app.py` 中写检测/分类/绘制的业务逻辑
5. **禁止** 使用 `os.path.join` 多次拼接路径 — 统一用 `pathlib.Path /`
6. **禁止** 删除现有测试文件来"通过"验证
7. **禁止** 引入不必要的依赖（PRD 未列出的包需要说明理由）

### 🔴 运行层面

8. **禁止** 强制用户安装 CUDA 或 GPU 驱动
9. **禁止** 在不提示的情况下自动下载模型文件
10. **禁止** 程序退出后残留摄像头占用（必须调用 `release()`）
11. **禁止** 修改 `PLAN.md` 进度时删除已完成记录（只能追加/标记）

### 🔴 模型层面

12. **禁止** 假设模型一定可用 — 必须有 MockClassifier 降级路径
13. **禁止** 假设标签顺序与模型训练时一致 — 必须从 JSON 加载
14. **禁止** 对 NaN 或空关键点数据执行分类推理

---

## 10. 边界情况处理规范

| 场景 | 预期行为 |
|------|---------|
| 摄像头打不开 | 输出错误 `Camera source not available`，退出码非 0 |
| 没有检测到手 | 显示 `No hand detected`，跳过分类逻辑，不报错 |
| 检测到多只手 | 默认取第一只手 |
| 模型文件不存在 | 输出具体路径错误，降级到 MockClassifier，继续运行 |
| 标签文件不存在 | 输出具体路径错误，退出 |
| 置信度 < 0.6 | 显示 `Unknown` |
| 用户按 `q` | 释放摄像头 + MediaPipe + 销毁窗口，正常退出 |
| 非法 `--mode` 参数 | 输出清晰错误提示，列出合法值：`alphabet`, `number` |

---

## 11. 版本规划路线

```
v0.1 MVP       摄像头 + MediaPipe 检测 + MockClassifier + 窗口显示
v0.2 模型接入  真实 .pth 权重加载 + alphabet/number 双模式
v0.3 增强版    FPS、置信度阈值、错误提示、完整 README
v0.4 可扩展    数据采集脚本 + 训练脚本 + 自定义分类器
```

- 当前正在实施：**Phase 1 — 项目初始化**
- 详细进度见 `PLAN.md`

---

## 12. 风险点提醒

1. **模型结构不匹配**：参考项目的 `.pth` 权重依赖特定的 CNNModel 网络结构。如果未来替换模型，必须确保网络定义与权重匹配，否则 `torch.load()` 会失败。
2. **数据集差异**：不同数据集（SIBI、ASL 等）的标签映射不同。加载权重时务必核对 `labels/*.json` 与训练时的类别顺序一致。
3. **光照/背景**：MediaPipe 对光照有一定容忍度，但极端光照（过暗/过曝）、严重遮挡仍会导致检测失败。
4. **左右手**：MVP 不做左右手区分。部分手势镜像后可能被错误分类。未来可通过 `handedness` 字段优化。
