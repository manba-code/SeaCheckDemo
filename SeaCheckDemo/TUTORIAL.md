# SeaCheck 项目运行教程

## 一、项目简介

SeaCheck 是一个基于人工智能的船员心理健康实时监测系统。系统通过多模态分析技术，综合面部表情、身体姿态和语言内容，实时评估船员的心理健康状态，并提供预警和干预建议。

## 二、环境要求

- **操作系统**：Windows / Linux / macOS
- **Python**：3.8 或更高版本
- **摄像头**：支持 OpenCV 调用的 USB 摄像头或内置摄像头
- **网络**：安装依赖时需要联网

## 三、安装与运行方式

### 方式一：使用虚拟环境运行（推荐）

虚拟环境可以为项目创建独立的 Python 运行环境，避免依赖冲突，是 Python 开发的最佳实践。

#### 步骤 1：进入项目目录

```bash
cd d:\javalearning\SeaCheckDemo
```

#### 步骤 2：创建虚拟环境

```bash
python -m venv venv
```

执行后会在当前目录创建 `venv` 文件夹，包含独立的 Python 环境。

#### 步骤 3：激活虚拟环境

**Windows 系统：**
```bash
venv\Scripts\activate
```

**Linux / macOS：**
```bash
source venv/bin/activate
```

激活成功后，命令行提示符前会显示 `(venv)` 标识。

#### 步骤 4：安装依赖

```bash
pip install -r requirements.txt
```

**加速安装（国内镜像）：**
```bash
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

#### 步骤 5：验证安装

```bash
python -c "import cv2; import mediapipe; import flask; print('所有依赖安装成功！')"
```

#### 步骤 6：启动项目

```bash
python app.py
```

启动成功后终端显示：
```
* Running on http://0.0.0.0:5000
```

#### 步骤 7：访问系统

打开浏览器，访问：`http://localhost:5000`

#### 退出虚拟环境

```bash
deactivate
```

---

### 方式二：直接安装依赖运行（不推荐）

直接在系统 Python 环境中安装依赖，可能导致版本冲突。

#### 步骤 1：安装依赖

```bash
pip install -r requirements.txt
```

#### 步骤 2：启动项目

```bash
python app.py
```

#### 访问系统

打开浏览器，访问：`http://localhost:5000`

---

## 四、两种方式对比

| 对比项 | 虚拟环境运行 | 直接安装依赖 |
| :--- | :--- | :--- |
| **环境隔离** | ✅ 完全隔离 | ❌ 无隔离 |
| **依赖冲突** | ✅ 不会冲突 | ❌ 可能冲突 |
| **项目管理** | ✅ 易于管理 | ❌ 难以管理 |
| **推荐程度** | ⭐⭐⭐⭐⭐ | ⭐⭐ |

## 五、使用说明

### 1. 开启视频监测

1. 点击页面左侧的 **「开启摄像头」** 按钮
2. 浏览器请求摄像头权限时，点击 **「允许」**
3. 视频画面实时显示，系统开始心理状态分析

### 2. 查看分析结果

- **情绪分析面板**：显示综合心理状态及各维度分析结果
- **预警状态**：显示当前预警级别和持续时间
- **干预建议**：根据分析结果提供疏导话术和行动建议

### 3. 语言分析

在「语言分析输入」区域输入文本内容，点击「分析语言」按钮进行文本心理分析。

### 4. 查看历史记录

页面底部显示检测历史记录，可点击「刷新」按钮更新数据。

## 六、常见问题

### Q1：摄像头无法打开？

1. 检查摄像头是否被其他程序占用
2. 修改 `config.py` 中的 `CAMERA_INDEX`（如改为 1 或 2）
3. 确认浏览器有摄像头访问权限

### Q2：依赖安装失败？

1. 确保使用 Python 3.8+ 版本
2. 使用国内镜像源：
   ```bash
   pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
   ```
3. 尝试单独安装失败的库：
   ```bash
   pip install opencv-python
   pip install mediapipe
   ```

### Q3：页面无法访问？

1. 检查防火墙是否开放 5000 端口
2. 尝试使用 `http://127.0.0.1:5000` 访问
3. 确认项目已成功启动

### Q4：虚拟环境激活失败？

**Windows 用户**：尝试使用完整路径激活：
```bash
d:\javalearning\SeaCheckDemo\venv\Scripts\activate
```

## 七、项目结构

```
SeaCheckDemo/
├── app.py                 # 主应用入口
├── config.py              # 配置文件
├── requirements.txt       # 依赖列表
├── sea_check.db          # SQLite 数据库
├── core/                 # 核心分析模块
├── knowledge/            # 知识规则库
├── database/             # 数据库模块
├── templates/            # HTML 模板
├── static/               # 静态资源
└── tests/                # 测试模块
```

## 八、技术支持

如有问题，请联系项目开发者。

---

**注意**：本系统仅供辅助参考，不能替代专业心理评估。如发现严重心理问题，请及时寻求专业帮助。