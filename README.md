# Manhua Generator (MGen) - 自动化漫画生产工作台

一个基于 Python 和 Vue 3 的 WebUI 工具，旨在将"从单张参考图到连续成人漫画"的生产过程流水线化。系统采用**向导式（Wizard）**设计，集成大模型（LLM）、图像生成模型（Nano Banana/扩展）、本地训练（Kohya_ss）和批量生产（ComfyUI），强调"人机回环（Human-in-the-Loop）"。

## 功能特性

### 🟢 步骤一：立项与构思
- 参考图上传
- LLM 自动优化故事背景（生成 3 个详细方案）
- 交互式追问（自动生成 3-5 个问题）
- 生成最终故事大纲（Story Bible）

### 🔵 步骤二：资产生产与清洗
- 自动生成角色表（Character Sheet）
- 批量生成训练图片（可配置数量、类型）
- WD14 自动打标
- 人工审查界面（图片+标签编辑）

### 🟠 步骤三：LoRA 训练
- Kohya_ss 集成训练
- 实时训练日志（WebSocket）
- 自动部署到 ComfyUI

### 🟣 步骤四：分镜与草图
- LLM 生成 JSON 格式分镜表
- 可编辑分镜表格
- 支持上传控制草图/骨架图

### 🔴 步骤五：批量生产车间
- ComfyUI 批量生成
- 实时预览和进度
- 单帧精修功能

## 技术栈

### 后端
- **FastAPI**: 高性能异步 Web 框架
- **WebSocket**: 实时通信
- **SQLite**: 轻量级任务状态存储（内存实现，可扩展）

### 前端
- **Vue 3**: 渐进式 JavaScript 框架
- **Element Plus**: Vue 3 UI 组件库
- **Vite**: 快速构建工具

### 集成服务
- **LLM**: Gemini / OpenAI GPT
- **图像生成**: Nano Banana（可扩展 Midjourney/DALL-E）
- **训练**: Kohya_ss
- **批量生产**: ComfyUI

## 安装与配置

### 环境要求
- Python 3.8+
- Node.js 16+
- ComfyUI（需单独安装）
- Kohya_ss（需单独安装，可选）

### 1. 克隆项目
```bash
git clone <repository-url>
cd mgen
```

### 2. 后端设置

创建虚拟环境：
```bash
py -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell
```

安装依赖：
```bash
pip install -r requirements.txt
```

配置 `config.yaml`：
```yaml
llm:
  provider: "gemini"  # 或 "openai"
  gemini:
    api_key: "your-api-key"
  
image_generation:
  provider: "nanobanana"
  nanobanana:
    api_url: "http://localhost:7860"

comfyui:
  api_url: "http://localhost:8188"
  workflow_template: "templates/manga_workflow.json"
```

### 3. 前端设置

```bash
cd frontend
npm install
```

### 4. 启动服务

**启动后端**（端口 11000）：
```bash
cd backend
py -m uvicorn app.main:app --host 0.0.0.0 --port 11000
```

**启动前端**（端口 11001）：
```bash
cd frontend
npm run dev
```

访问 `http://localhost:11001` 使用 WebUI。

## 项目结构

```
mgen/
├── backend/                 # 后端代码
│   ├── app/
│   │   ├── api/            # API 路由
│   │   ├── core/           # 核心功能（LLM、图像生成等）
│   │   ├── models/         # 数据模型
│   │   ├── services/       # 业务逻辑
│   │   └── utils/          # 工具函数
│   └── main.py             # FastAPI 入口
├── frontend/                # 前端代码
│   ├── src/
│   │   ├── components/     # Vue 组件
│   │   ├── views/          # 视图
│   │   ├── api/            # API 调用
│   │   └── utils/          # 工具函数
│   └── package.json
├── user_projects/           # 用户项目存储
│   └── {project_id}/
│       ├── assets_raw/     # 原始资产
│       ├── assets_training/# 训练资产
│       ├── models/         # LoRA 模型
│       ├── storyboard/     # 分镜 JSON
│       └── outputs/         # 最终输出
├── templates/               # ComfyUI 工作流模板
├── config.yaml              # 配置文件
└── requirements.txt         # Python 依赖
```

## 使用流程

1. **创建项目**: 上传参考图，输入项目信息
2. **优化背景**: 使用 LLM 优化故事背景，回答追问
3. **生成资产**: 自动生成训练图片和标签
4. **审查资产**: 检查并编辑图片标签
5. **训练模型**: 配置参数并开始 LoRA 训练
6. **生成分镜**: LLM 生成分镜表，可手动编辑
7. **批量生产**: 使用 ComfyUI 批量生成最终漫画

## API 文档

启动后端后，访问 `http://localhost:11000/docs` 查看 Swagger API 文档。

## 配置说明

### LLM 配置
- **Gemini**: 需要 Google API Key
- **OpenAI**: 需要 OpenAI API Key

### 图像生成配置
- **Nano Banana**: 需要本地运行 Nano Banana 服务
- 其他提供商（Midjourney/DALL-E）为预留接口

### ComfyUI 配置
- 需要本地运行 ComfyUI（默认端口 8188）
- 工作流模板位于 `templates/manga_workflow.json`

### Kohya_ss 配置
- 需要配置 `train_network.py` 脚本路径
- 需要指定底模路径

## 开发说明

### 代码规范
- 所有方法、参数和关键逻辑都有注释
- 注释与代码保持同步
- 日志输出默认关闭调试模式，可在配置中开启
- 单元测试位于 `backend/tests/`

### 扩展性设计
- **图像生成**: 实现 `ImageGenerator` 接口即可添加新提供商
- **LLM**: 实现 `LLMClient` 接口即可添加新模型
- **工作流**: 修改 `templates/manga_workflow.json` 自定义 ComfyUI 工作流

## 测试

运行单元测试：
```bash
cd backend
pytest tests/
```

## 许可证

见 LICENSE 文件。

## 贡献

欢迎提交 Issue 和 Pull Request。

## 更新日志

### v1.0.0
- 初始版本
- 实现五步向导流程
- 集成 LLM、图像生成、训练和批量生产功能
