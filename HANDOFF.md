HANDOFF CONTEXT
===============

USER REQUESTS (AS-IS)
---------------------
- "继续phase 2" (Phase 2 implemented)
- "按照plan文档逐个phase推进" (Ralph Loop activated)
- "写一个handoff文档总结上下文。还有为什么会用到中文路径，用的不是相对路径吗"

GOAL
----
Complete v0.1 MVP: connect all modules (camera -> hand_detector -> classifier -> visualizer -> app.py main loop) and get the real-time sign language recognition demo running.

WORK COMPLETED
--------------
- Phase 1 complete: Created project structure, requirements.txt, config.yaml, src/__init__.py, src/utils.py (path resolution, file validation, logger). All dependencies installed in pytorch conda env.
- Phase 2 complete: Implemented CameraStream class in src/camera.py with OpenCV VideoCapture, resolution config, context manager support, and proper error handling (RuntimeError when camera unavailable).
- Phase 3 in progress: Implemented HandDetector class using MediaPipe Tasks API (HandLandmarker) in src/hand_detector.py. Includes landmark extraction (21 points), Min-Max normalization, handedness detection, and annotated frame drawing. Successfully tested with blank frame (no hand detected = False).
- Downloaded hand_landmarker.task model (7.8 MB) from Google's official storage.
- Discovered that MediaPipe 0.10.35 for Windows has removed the old mp.solutions.hands API and only supports the Tasks API (HandLandmarker).
- Discovered that MediaPipe's C++ native library cannot handle Unicode/Chinese characters in file paths on Windows.
- **Fixed**: Moved project to `D:\work\Project\sign-language-recognition` (ASCII-only). All tests pass.

CURRENT STATE
-------------
- Python environment: D:\develop_tools\anaconda3\envs\pytorch (conda env)
- Python version: 3.13.9
- Dependencies installed: opencv-python 4.13.0, mediapipe 0.10.35, torch 2.9.0+cu130, numpy 2.3.3, pandas 3.0.2, PyYAML 6.0.2
- CUDA available: True (PyTorch with CUDA 13.0 support)
- CameraStream: ✅ Working
- HandDetector: ✅ Working (model loads, detection works, no-hand case handled)
- Project path: D:\work\Project\sign-language-recognition (pure ASCII, no Chinese path issue)

PENDING TASKS (Phases 4-10 remain)
-----------------------------------
- Phase 4: Implement classifier module (src/classifier.py + CNNModel.py) - GestureClassifier with .pth model loading, MockClassifier fallback
- Phase 5: Implement visualizer module (src/visualizer.py) - draw prediction, FPS, mode info
- Phase 6: Implement config loader (src/config_loader.py) - read config.yaml, merge defaults
- Phase 7: Implement main loop (app.py) - argparse, module orchestration, q-key exit
- Phase 8: Create label JSON files (labels/alphabet.json, labels/number.json)
- Phase 9: README documentation
- Phase 10: v0.1 MVP integration test

KEY FILES
---------
- src/camera.py - CameraStream class (Phase 2, complete)
- src/hand_detector.py - HandDetector class using MediaPipe Tasks API (Phase 3, complete)
- src/utils.py - Utility functions: resolve_path, validate_file, setup_logger
- src/__init__.py - Package init
- config.yaml - Camera, runtime, and model configuration
- requirements.txt - Python dependencies
- PLAN.md - Project plan and progress tracking
- AGENTS.md - Project constraints and development guidelines
- PRD.md - Product requirements document
- models/hand_landmarker.task - MediaPipe hand landmarker model file (7.8 MB, downloaded)

IMPORTANT DECISIONS
-------------------
- MediaPipe 0.10.35 removed mp.solutions.hands API. For Windows, only 0.10.30+ versions are available on PyPI, all using the new Tasks API. Use HandLandmarker from mediapipe.tasks.python.vision instead of old mp.solutions.hands.
- The HandLandmarker requires a separate .task model file (hand_landmarker.task, downloaded separately), unlike the old API which had built-in models.
- For live video, use RunningMode.VIDEO with timestamp_ms (int(time.time() * 1000)) via detect_for_video().
- Use mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame) to convert OpenCV frames to MediaPipe format.
- MediaPipe C++ native library cannot handle Chinese characters in file paths on Windows. This is a known MediaPipe limitation, not a project-level bug.

EXPLICIT CONSTRAINTS
--------------------
- 虚拟环境使用: D:\develop_tools\anaconda3\envs\pytorch
- 使用 pathlib.Path，禁止字符串拼接路径
- 所有函数必须有类型标注
- 禁止空except
- 禁止 # type: ignore
- app.py 只做编排不做具体实现
- 必须有 MockClassifier 降级路径
- 配置文件优先，config.yaml 缺失时使用默认值

CONTEXT FOR CONTINUATION
------------------------
- The project uses conda environment at D:\develop_tools\anaconda3\envs\pytorch. Use `& "D:\develop_tools\anaconda3\envs\pytorch\python.exe"` to run Python, or `conda run -n pytorch python` (note: conda run may not capture stdout properly in pwsh).
- The model file path issue: hand_landmarker.task is in models/ but MediaPipe C++ library can't open it because the full project path contains Chinese characters. Fix options:
  (a) Copy model file to a temp ASCII-only path before passing to BaseOptions
  (b) Move project to an ASCII-only path (e.g., D:\projects\sign-language-recognition)
  (c) Use relative path "models/hand_landmarker.task" - but the CWD would still resolve to the Chinese-named path
  BEST FIX: In HandDetector.__init__, check if model_path_str contains non-ASCII chars, and if so, copy to a temp ASCII path first.
- For Phase 4 (classifier), the CNNModel.py should be replicated from MonzerDev/Real-Time-Sign-Language-Recognition reference project. The model takes 63-dim input (21 landmarks x 3 coords) and outputs class predictions.
- For Phase 7 (app.py), use argparse with --mode, --source, --width, --height, --no-landmarks flags.

TO CONTINUE IN A NEW SESSION:
1. Press 'n' in OpenCode TUI to open a new session, or run 'opencode' in a new terminal
2. Paste the HANDOFF CONTEXT above as your first message
3. Add your request: "Continue from the handoff context above. [Your next task]"
