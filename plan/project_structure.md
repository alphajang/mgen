# Manhua Generator (MGen) 项目结构

## 目录结构

```
/workspace
├── plan/                          # 计划文档
│   └── project_structure.md      # 项目结构文档
├── backend/                       # 后端代码
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py               # FastAPI应用入口
│   │   ├── config.py             # 配置管理
│   │   ├── api/                  # API路由
│   │   │   ├── __init__.py
│   │   │   ├── projects.py       # 项目管理API
│   │   │   ├── step1_setup.py    # 步骤一API
│   │   │   ├── step2_assets.py   # 步骤二API
│   │   │   ├── step3_training.py # 步骤三API
│   │   │   ├── step4_storyboard.py # 步骤四API
│   │   │   └── step5_production.py # 步骤五API
│   │   ├── core/                 # 核心功能
│   │   │   ├── __init__.py
│   │   │   ├── image_generator.py # 图像生成接口抽象
│   │   │   ├── llm_client.py     # LLM客户端
│   │   │   ├── wd14_tagger.py    # WD14打标
│   │   │   └── comfyui_client.py # ComfyUI客户端
│   │   ├── models/               # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── project.py        # 项目模型
│   │   │   └── storyboard.py     # 分镜模型
│   │   ├── services/             # 业务逻辑服务
│   │   │   ├── __init__.py
│   │   │   ├── project_service.py
│   │   │   ├── training_service.py
│   │   │   └── production_service.py
│   │   └── utils/                # 工具函数
│   │       ├── __init__.py
│   │       ├── file_utils.py
│   │       └── websocket_manager.py
│   ├── requirements.txt
│   └── config.yaml               # 配置文件
├── frontend/                      # 前端代码
│   ├── src/
│   │   ├── main.js               # Vue应用入口
│   │   ├── App.vue               # 根组件
│   │   ├── router/               # 路由配置
│   │   │   └── index.js
│   │   ├── components/           # 组件
│   │   │   ├── WizardSteps.vue   # 向导步骤组件
│   │   │   ├── Step1Setup.vue    # 步骤一组件
│   │   │   ├── Step2Assets.vue   # 步骤二组件
│   │   │   ├── Step3Training.vue # 步骤三组件
│   │   │   ├── Step4Storyboard.vue # 步骤四组件
│   │   │   └── Step5Production.vue # 步骤五组件
│   │   ├── views/                # 视图
│   │   │   └── Home.vue
│   │   ├── api/                  # API调用
│   │   │   └── index.js
│   │   └── utils/                # 工具函数
│   │       └── websocket.js
│   ├── package.json
│   └── vite.config.js
├── user_projects/                 # 用户项目存储
│   └── {project_id}/
│       ├── assets_raw/           # 原始资产
│       ├── assets_training/      # 训练资产
│       ├── models/               # LoRA模型
│       ├── storyboard/           # 分镜JSON
│       └── outputs/              # 最终输出
├── templates/                     # ComfyUI工作流模板
│   └── manga_workflow.json
├── config.yaml                    # 主配置文件
├── requirements.txt               # Python依赖
└── README.md                      # 项目说明
```

## 技术栈

- 后端: FastAPI + WebSocket + SQLite
- 前端: Vue 3 + Element Plus + Vite
- 图像生成: Nano Banana (可扩展)
- LLM: Gemini/GPT (可配置)
- 训练: Kohya_ss
- 批量生产: ComfyUI
