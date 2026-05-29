# PRD：低配置实时手语/手势识别演示系统

## 1. 项目背景

本项目用于快速搭建一个可在普通笔记本电脑上运行的实时手语/手势识别演示系统。系统通过摄像头采集画面，使用 MediaPipe 进行手部检测和关键点提取，再使用轻量级分类器识别静态手势类别，并在实时画面中显示预测结果。

本 PRD 面向 Cursor、Windsurf、Claude Code、Trae 等 vibe coding 工具，目标是让 AI Coding Agent 可以直接根据本文档生成、整理和运行项目代码。

## 2. 项目目标

### 2.1 核心目标

- 在普通 CPU 笔记本上实现实时摄像头手势识别。
- 支持单手静态手语/手势识别，例如字母、数字或常见手势。
- 提供一个可直接运行的本地 Demo。
- 优先复用已有预训练模型，避免从零训练。
- 项目结构清晰，便于后续替换模型或扩展类别。

### 2.2 非目标

- 不做完整连续手语翻译。
- 不做语音合成、字幕翻译或复杂 NLP 语义理解。
- 不追求服务端高并发部署。
- 不要求使用 GPU。
- 不要求重新训练大模型。

## 3. 推荐技术路线

### 3.1 默认方案

采用：

```text
OpenCV 摄像头输入 → MediaPipe 手部关键点检测 → CNN/轻量分类器 → 实时显示预测结果
```

### 3.2 推荐参考项目

优先参考以下项目结构：

```text
MonzerDev/Real-Time-Sign-Language-Recognition
```

该项目包含实时摄像头识别入口、MediaPipe 手部检测模块、CNN 模型定义、训练脚本和预训练权重，适合作为低配置演示版的基础。

### 3.3 可选备用方案

如果预训练分类器运行不稳定，可以改为 MediaPipe 官方 Gesture Recognizer：

```text
OpenCV/MediaPipe Tasks → gesture_recognizer.task → 输出手势类别 + 手部关键点
```

该方案适合识别通用手势，例如：Open_Palm、Closed_Fist、Thumb_Up、Thumb_Down、Victory、Pointing_Up。

## 4. 用户画像

### 4.1 主要用户

- 需要快速完成课程设计、毕设 Demo、AI 应用展示的学生或开发者。
- 电脑配置一般，没有 NVIDIA 显卡。
- 希望直接运行一个摄像头实时识别 Demo。

### 4.2 使用场景

用户打开程序后，摄像头窗口启动。用户在摄像头前做出单个手势，系统实时识别并在画面上显示类别名称和置信度。

## 5. 功能需求

### 5.1 摄像头实时识别

#### 描述

系统应调用本地摄像头，实时读取视频帧，并在窗口中展示识别结果。

#### 功能点

- 默认使用电脑主摄像头，设备索引为 `0`。
- 支持通过命令行参数修改摄像头索引。
- 支持按 `q` 键退出程序。
- 每帧显示当前识别类别。
- 每帧显示置信度。
- 可选显示 FPS。

#### 验收标准

- 运行 `python app.py --source 0` 后可以打开摄像头窗口。
- 手部进入画面后，窗口中能看到手部关键点或识别结果。
- 按 `q` 后程序正常退出，不残留摄像头占用。

---

### 5.2 手部检测与关键点提取

#### 描述

使用 MediaPipe 检测手部，并提取手部关键点作为分类器输入。

#### 功能点

- 检测单手为主。
- 获取 21 个手部关键点。
- 支持绘制关键点和骨架。
- 当未检测到手部时，显示提示：`No hand detected`。

#### 验收标准

- 摄像头中出现手部时，系统能稳定检测到手。
- 未出现手部时，不应报错或崩溃。
- 检测失败时应跳过分类逻辑。

---

### 5.3 手势分类

#### 描述

将手部关键点或处理后的手部数据输入分类器，输出手势类别。

#### 功能点

- 支持加载预训练模型权重。
- 支持字母模型和数字模型二选一。
- 支持类别映射表，例如 `labels.json`。
- 输出 top-1 类别。
- 可选输出 top-k 类别。
- 支持置信度阈值过滤。

#### 默认阈值

```text
confidence_threshold = 0.6
```

当置信度低于阈值时显示：

```text
Unknown
```

#### 验收标准

- 程序启动时能成功加载模型文件。
- 做出训练集中已有的静态手势时，系统能输出对应类别。
- 置信度过低时显示 `Unknown`。

---

### 5.4 模型切换

#### 描述

用户可以通过命令行参数选择字母模型或数字模型。

#### 命令示例

```bash
python app.py --mode alphabet
python app.py --mode number
```

#### 功能点

- `--mode alphabet`：加载字母分类模型。
- `--mode number`：加载数字分类模型。
- 参数非法时给出清晰错误提示。

#### 验收标准

- 不同模式加载不同模型文件。
- 模型文件不存在时给出明确报错，而不是直接崩溃。

---

### 5.5 结果展示

#### 描述

在 OpenCV 窗口中展示实时预测结果。

#### 展示内容

- 手势类别。
- 置信度。
- FPS。
- 手部关键点。
- 当前模式：alphabet / number。

#### 示例显示

```text
Mode: alphabet
Prediction: A
Confidence: 0.92
FPS: 28.4
```

#### 验收标准

- 识别结果显示在画面左上角。
- 字体清晰可读。
- 不遮挡主要手部区域。

---

### 5.6 配置文件

#### 描述

将模型路径、类别映射、阈值等配置放到配置文件中，便于修改。

#### 推荐文件

```text
config.yaml
```

#### 示例配置

```yaml
camera:
  default_source: 0
  width: 1280
  height: 720

runtime:
  show_landmarks: true
  show_fps: true
  confidence_threshold: 0.6

models:
  alphabet:
    weight_path: "models/CNN_model_alphabet_SIBI.pth"
    labels_path: "labels/alphabet.json"
  number:
    weight_path: "models/CNN_model_number_SIBI.pth"
    labels_path: "labels/number.json"
```

#### 验收标准

- 修改配置文件后，无需改代码即可切换模型路径和阈值。
- 配置项缺失时有默认值或清晰报错。

## 6. 非功能需求

### 6.1 性能要求

- 普通 CPU 笔记本可运行。
- 目标帧率：15 FPS 以上。
- 摄像头分辨率默认 1280x720，可降级到 640x480。
- 单帧延迟尽量低于 100ms。

### 6.2 易用性要求

- 新用户按照 README 操作，10 分钟内可以跑通 Demo。
- 提供清晰的安装命令。
- 常见问题要写入 README。
- 报错信息要尽量可读。

### 6.3 可维护性要求

- 检测、分类、配置、UI 显示逻辑分模块。
- 不要把所有逻辑都写在一个脚本里。
- 所有路径使用 `pathlib.Path`，避免 Windows 路径问题。
- 提供基础日志输出。

### 6.4 兼容性要求

- Python 版本建议：3.9 - 3.11。
- 支持 Windows 优先。
- 尽量兼容 macOS 和 Linux。
- 不强制依赖 CUDA。

## 7. 推荐项目目录结构

```text
sign-language-demo/
├── PRD.md
├── README.md
├── requirements.txt
├── config.yaml
├── app.py
├── src/
│   ├── __init__.py
│   ├── camera.py
│   ├── hand_detector.py
│   ├── classifier.py
│   ├── visualizer.py
│   ├── config_loader.py
│   └── utils.py
├── models/
│   ├── CNN_model_alphabet_SIBI.pth
│   └── CNN_model_number_SIBI.pth
├── labels/
│   ├── alphabet.json
│   └── number.json
├── scripts/
│   ├── download_models.md
│   └── test_camera.py
└── assets/
    └── demo.gif
```

## 8. 技术栈

### 8.1 必选依赖

```text
opencv-python
mediapipe
torch
numpy
pandas
PyYAML
```

### 8.2 可选依赖

```text
rich
loguru
onnxruntime
streamlit
```

### 8.3 requirements.txt 示例

```txt
opencv-python>=4.8.0
mediapipe>=0.10.0
torch>=2.0.0
numpy>=1.23.0
pandas>=1.5.0
PyYAML>=6.0.0
```

## 9. 命令行设计

### 9.1 启动实时识别

```bash
python app.py --mode alphabet --source 0
```

### 9.2 数字识别模式

```bash
python app.py --mode number --source 0
```

### 9.3 降低分辨率运行

```bash
python app.py --mode alphabet --source 0 --width 640 --height 480
```

### 9.4 隐藏关键点

```bash
python app.py --mode alphabet --no-landmarks
```

## 10. 关键模块设计

### 10.1 app.py

职责：

- 解析命令行参数。
- 加载配置。
- 初始化摄像头、手部检测器、分类器、可视化模块。
- 运行主循环。
- 处理退出和资源释放。

### 10.2 src/camera.py

职责：

- 封装 OpenCV 摄像头读取。
- 设置分辨率。
- 处理摄像头打开失败。
- 提供 `read()` 和 `release()` 方法。

### 10.3 src/hand_detector.py

职责：

- 初始化 MediaPipe Hands。
- 对输入帧检测手部。
- 返回关键点数据。
- 可选返回绘制后的图像。

### 10.4 src/classifier.py

职责：

- 加载 PyTorch 模型权重。
- 加载类别标签。
- 对关键点或处理后的输入做预测。
- 返回类别、置信度和 top-k 结果。

### 10.5 src/visualizer.py

职责：

- 在画面上绘制预测结果。
- 绘制 FPS、模式、置信度。
- 绘制错误提示。

### 10.6 src/config_loader.py

职责：

- 读取 `config.yaml`。
- 合并默认配置。
- 校验模型路径和标签路径。

## 11. AI Coding Agent 实施任务拆分

### Task 1：初始化项目结构

请创建上述目录结构，并生成以下文件：

- `README.md`
- `requirements.txt`
- `config.yaml`
- `app.py`
- `src/camera.py`
- `src/hand_detector.py`
- `src/classifier.py`
- `src/visualizer.py`
- `src/config_loader.py`
- `src/utils.py`

要求：

- 所有 Python 代码使用类型标注。
- 路径处理使用 `pathlib.Path`。
- 提供基础异常处理。

---

### Task 2：实现摄像头模块

请实现 `CameraStream` 类：

```python
class CameraStream:
    def __init__(self, source: int = 0, width: int = 1280, height: int = 720):
        ...

    def read(self):
        ...

    def release(self):
        ...
```

要求：

- 摄像头无法打开时抛出清晰异常。
- 支持设置宽高。
- 返回 `(success, frame)`。

---

### Task 3：实现 MediaPipe 手部检测模块

请实现 `HandDetector` 类：

```python
class HandDetector:
    def __init__(self, max_num_hands: int = 1, detection_confidence: float = 0.5, tracking_confidence: float = 0.5):
        ...

    def detect(self, frame):
        ...

    def close(self):
        ...
```

返回结构建议：

```python
{
    "has_hand": True,
    "landmarks": [...],
    "handedness": "Right",
    "annotated_frame": frame
}
```

要求：

- 使用 MediaPipe Hands。
- 输出 21 个关键点。
- 每个关键点包含 `x`, `y`, `z`。
- 没有手时返回 `has_hand=False`。

---

### Task 4：实现分类器模块

请实现 `GestureClassifier` 类：

```python
class GestureClassifier:
    def __init__(self, weight_path: str, labels_path: str, confidence_threshold: float = 0.6):
        ...

    def predict(self, landmarks):
        ...
```

返回结构：

```python
{
    "label": "A",
    "confidence": 0.92,
    "is_confident": True
}
```

要求：

- 支持加载 `.pth` 权重。
- 支持从 JSON 加载标签。
- 如果暂时无法适配现有 CNN 权重结构，可以先实现 MockClassifier，并在 README 中标记 TODO。
- 分类器输入格式必须集中封装，方便后续适配不同模型。

---

### Task 5：实现实时主循环

请在 `app.py` 中实现：

```text
读取摄像头帧 → 手部检测 → 分类预测 → 绘制结果 → 显示窗口 → q退出
```

要求：

- 支持命令行参数。
- 支持错误提示。
- 支持 FPS 计算。
- 正常释放摄像头和 MediaPipe 资源。

---

### Task 6：生成 README

README 必须包含：

- 项目简介。
- 环境要求。
- 安装步骤。
- 模型文件放置说明。
- 运行命令。
- 常见问题。
- 后续扩展方向。

## 12. 预期 README 运行流程

```bash
# 1. 创建虚拟环境
python -m venv .venv

# 2. Windows 激活环境
.venv\Scripts\activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 放置模型文件
# 将预训练模型放入 models/ 目录

# 5. 运行字母识别
python app.py --mode alphabet --source 0

# 6. 运行数字识别
python app.py --mode number --source 0
```

## 13. 类别标签设计

### 13.1 alphabet.json 示例

```json
{
  "0": "A",
  "1": "B",
  "2": "C",
  "3": "D",
  "4": "E",
  "5": "F",
  "6": "G",
  "7": "H",
  "8": "I",
  "9": "J",
  "10": "K",
  "11": "L",
  "12": "M",
  "13": "N",
  "14": "O",
  "15": "P",
  "16": "Q",
  "17": "R",
  "18": "S",
  "19": "T",
  "20": "U",
  "21": "V",
  "22": "W",
  "23": "X",
  "24": "Y",
  "25": "Z"
}
```

### 13.2 number.json 示例

```json
{
  "0": "0",
  "1": "1",
  "2": "2",
  "3": "3",
  "4": "4",
  "5": "5",
  "6": "6",
  "7": "7",
  "8": "8",
  "9": "9"
}
```

## 14. 边界情况处理

| 场景 | 预期处理 |
|---|---|
| 摄像头打不开 | 输出错误：Camera source not available |
| 没有检测到手 | 显示 No hand detected |
| 检测到多只手 | 默认只取第一只手 |
| 模型文件不存在 | 输出模型路径错误 |
| 标签文件不存在 | 输出标签路径错误 |
| 置信度过低 | 显示 Unknown |
| 用户按 q | 释放资源并退出 |

## 15. 验收标准

### 15.1 最小可用版本 MVP

满足以下条件即可认为 MVP 完成：

- 可以通过 `python app.py --mode alphabet --source 0` 启动。
- 可以打开摄像头窗口。
- 可以检测手部关键点。
- 可以加载分类器或 MockClassifier。
- 可以在窗口显示预测结果或 Unknown。
- 可以按 `q` 正常退出。

### 15.2 完整演示版本

满足以下条件即可认为完整演示版本完成：

- 支持 alphabet 和 number 两种模式。
- 可以加载真实 `.pth` 预训练模型。
- 类别标签显示正确。
- FPS 在普通笔记本上达到 15 以上。
- README 可指导新用户完整跑通。
- 常见报错都有明确提示。

## 16. 后续扩展方向

### 16.1 训练自定义手势

增加数据采集脚本：

```bash
python scripts/collect_landmarks.py --label hello
```

将采集的关键点保存为 CSV，用于训练 SVM、RandomForest、MLP 或 CNN 分类器。

### 16.2 增加 Web UI

可选使用 Streamlit 或 Flask 实现浏览器界面。

### 16.3 增加动态手语识别

未来可引入时序模型：

```text
多帧关键点序列 → LSTM / Transformer / TCN → 动态手语类别
```

### 16.4 导出轻量部署格式

可选支持：

- ONNX
- TorchScript
- TensorFlow Lite

## 17. 风险与注意事项

### 17.1 模型适配风险

不同项目的 `.pth` 权重可能依赖特定 CNN 结构。如果模型结构不一致，直接加载会失败。因此必须保留模型结构定义文件，并确保权重和网络结构匹配。

### 17.2 数据集差异风险

不同手语数据集的类别、手势标准和标签顺序可能不同。必须确认标签映射和模型训练时的类别顺序一致。

### 17.3 光照和背景影响

虽然 MediaPipe 对背景依赖较低，但光照不足、手部遮挡、摄像头模糊仍会影响识别效果。

### 17.4 左右手差异

部分手势对左右手敏感。MVP 阶段默认只支持单手，不强制区分左右手。

## 18. 给 AI Coding Agent 的实现原则

请遵循以下原则生成代码：

1. 优先保证 Demo 能跑起来，不要过度工程化。
2. 所有模块要有清晰异常提示。
3. 不要强制用户安装 CUDA。
4. 不要把路径写死为某个开发者电脑路径。
5. 模型加载失败时，允许降级到 MockClassifier，保证摄像头和手部检测流程仍可演示。
6. 对关键函数添加简短注释。
7. README 中明确说明模型文件需要用户自行放入 `models/` 目录。
8. 保持代码结构简单，便于初学者理解和修改。

## 19. 版本规划

### v0.1 MVP

- 摄像头打开。
- MediaPipe 手部检测。
- MockClassifier。
- 实时窗口显示。

### v0.2 预训练模型接入

- 加载 `.pth` 权重。
- 支持 alphabet / number 模式。
- 支持 labels JSON。

### v0.3 演示增强

- 增加 FPS。
- 增加置信度阈值。
- 增加错误提示。
- 增加 README 和 FAQ。

### v0.4 可扩展训练

- 增加数据采集脚本。
- 增加自定义分类器训练脚本。
- 支持导出模型。

## 20. 一句话项目定义

这是一个面向低配置电脑的实时静态手语/手势识别 Demo：用 OpenCV 读取摄像头，用 MediaPipe 提取手部关键点，用轻量分类器识别字母、数字或常见手势，并在本地窗口中实时显示结果。
