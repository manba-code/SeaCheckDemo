# SeaCheck - 船员心理健康监测系统

## 项目简介

SeaCheck 是一个基于人工智能的船员心理健康实时监测系统。系统通过多模态分析技术，综合面部表情、身体姿态和语言内容，实时评估船员的心理健康状态，并提供预警和干预建议。

## 功能特性

### 核心功能

- **📹 实时视频监测**：通过摄像头实时捕捉船员面部表情和身体姿态
- **😊 面部表情分析**：识别 7 种基本情绪（开心、悲伤、愤怒、恐惧、厌恶、惊讶、中性）
- **🧍 姿态心理分析**：分析身体语言判断心理状态（放松、抑郁、愤怒、恐惧、隐瞒等）
- **💬 语言内容分析**：通过文本输入分析语言中的心理信号
- **🔄 多模态融合**：综合面部、姿态、语言三种信号进行加权融合分析
- **⚠️ 智能预警系统**：4 级预警机制，根据心理状态持续时间和严重程度自动预警
- **💡 干预建议生成**：根据预警级别自动生成疏导话术和行动建议
- **📋 历史记录查询**：保存检测记录，支持历史数据查看

### 心理状态分类

| 状态 | 中文 | 说明 |
|------|------|------|
| relaxed | 放松/正常 | 心理状态良好 |
| depression | 抑郁倾向 | 情绪低落，需要关注 |
| anger | 愤怒/烦躁 | 情绪激动，需要疏导 |
| fear | 焦虑/恐惧 | 存在担忧或恐惧情绪 |
| concealment | 隐瞒/防御 | 可能存在心理防御 |

### 预警级别

| 级别 | 说明 | 干预措施 |
|------|------|----------|
| 0 级 | 正常 | 无需干预 |
| 1 级 | 轻度异常 | 关注观察 |
| 2 级 | 中度异常 | 主动沟通 |
| 3 级 | 重度异常 | 及时干预 |
| 4 级 | 危机状态 | 紧急干预 |

## 技术栈

- **后端框架**：Flask 2.2+
- **实时通信**：Flask-SocketIO + Eventlet
- **计算机视觉**：OpenCV 4.8+
- **AI 模型**：MediaPipe（面部网格、姿态估计）
- **数据处理**：NumPy、Pillow
- **数据库**：SQLite
- **前端**：HTML5 + CSS3 + JavaScript + Socket.IO

## 环境要求

- **操作系统**：Windows / Linux / macOS
- **Python**：3.8 或更高版本
- **摄像头**：支持 OpenCV 调用的 USB 摄像头或内置摄像头

## 安装步骤

### 1. 克隆或下载项目

将项目文件复制到本地目录。

### 2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 验证安装

```bash
python -c "import cv2; import mediapipe; import flask; print('所有依赖安装成功！')"
```

## 启动方式

### 方式一：直接启动

```bash
python app.py
```

### 方式二：指定端口启动

```bash
# Windows
set FLASK_APP=app.py
flask run --host=0.0.0.0 --port=5000

# Linux/macOS
export FLASK_APP=app.py
flask run --host=0.0.0.0 --port=5000
```

启动成功后，终端会显示：

```
* Running on http://0.0.0.0:5000
```

### 方式三：外网访问（可选）

如需外网访问，可使用 ngrok 等内网穿透工具：

```bash
# 安装 pyngrok
pip install pyngrok

# 运行内网穿透
python start_tunnel.py
```

## 使用说明

### 1. 访问系统

打开浏览器，访问：`http://localhost:5000`

### 2. 开启视频监测

1. 点击页面左侧的 **"开启摄像头"** 按钮
2. 系统会请求摄像头权限，请点击"允许"
3. 视频画面将实时显示，同时开始心理状态分析

### 3. 查看分析结果

- **情绪分析面板**：显示综合心理状态及各维度分析结果
- **预警状态**：显示当前预警级别和持续时间
- **干预建议**：根据分析结果提供疏导话术和行动建议

### 4. 语言分析

在"语言分析输入"区域输入船员的语言内容，点击"分析语言"按钮进行文本心理分析。

### 5. 查看历史记录

页面底部显示检测历史记录，可点击"刷新"按钮更新数据。

## 配置说明

主要配置项在 `config.py` 文件中：

```python
# 摄像头配置
CAMERA_INDEX = 0        # 摄像头索引（0 为默认摄像头）
CAMERA_FPS = 15         # 帧率

# 分析权重配置
FACE_WEIGHT = 0.5       # 面部表情权重
POSE_WEIGHT = 0.3       # 姿态分析权重
SPEECH_WEIGHT = 0.2     # 语言分析权重

# 预警阈值（秒）
WARNING_DURATION_LEVEL2 = 60   # 2级预警持续时间阈值
WARNING_DURATION_LEVEL3 = 180  # 3级预警持续时间阈值
```

## 项目结构

```
SeaCheckDemo/
├── app.py                 # 主应用入口
├── config.py              # 配置文件
├── requirements.txt       # 依赖列表
├── sea_check.db          # SQLite 数据库
│
├── core/                  # 核心分析模块
│   ├── face_analyzer.py   # 面部表情分析
│   ├── pose_analyzer.py   # 姿态心理分析
│   ├── speech_analyzer.py # 语言内容分析
│   ├── emotion_engine.py  # 情绪融合引擎
│   ├── warning_assessor.py# 预警评估器
│   └── suggestion_engine.py# 建议生成器
│
├── knowledge/             # 知识规则库
│   ├── emotion_rules.py   # 情绪识别规则
│   ├── pose_rules.py      # 姿态分析规则
│   ├── speech_rules.py    # 语言分析规则
│   ├── warning_rules.py   # 预警规则
│   └── intervention.py    # 干预措施库
│
├── database/              # 数据库模块
│   └── db_manager.py      # 数据库管理器
│
├── templates/             # HTML 模板
│   └── index.html         # 主页面
│
├── static/                # 静态资源
│   ├── css/style.css      # 样式文件
│   └── js/main.js         # 前端脚本
│
└── tests/                 # 测试模块
    └── test_modules.py    # 单元测试
```

## API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 主页面 |
| `/api/start_camera` | POST | 开启摄像头 |
| `/api/stop_camera` | POST | 关闭摄像头 |
| `/api/analyze_text` | POST | 文本心理分析 |
| `/api/history` | GET | 获取历史记录 |
| `/api/warnings` | GET | 获取预警列表 |
| `/api/warning_stats` | GET | 获取预警统计 |
| `/api/resolve_warning/<id>` | POST | 解除预警 |

## 常见问题

### Q: 摄像头无法打开？

1. 检查摄像头是否被其他程序占用
2. 尝试修改 `config.py` 中的 `CAMERA_INDEX`（如改为 1 或 2）
3. 确认浏览器有摄像头访问权限

### Q: 依赖安装失败？

1. 确保使用 Python 3.8+ 版本
2. 尝试使用国内镜像源：
   ```bash
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```

### Q: 页面无法访问？

1. 检查防火墙是否开放 5000 端口
2. 尝试使用 `127.0.0.1:5000` 访问

## 技术支持

如有问题，请联系项目开发者。

---

**注意**：本系统仅供辅助参考，不能替代专业心理评估。如发现严重心理问题，请及时寻求专业帮助。
