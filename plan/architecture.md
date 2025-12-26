# Manhua Generator (MGen) Architecture

## 1. Overview
MGen is a wizard-style automated manga production workbench. It integrates LLMs, Image Generation (Nano Banana), Local Training (Kohya_ss), and ComfyUI.

## 2. Tech Stack
- **Frontend**: Vue 3 + Element Plus + Vite
- **Backend**: Python FastAPI
- **Database**: SQLite
- **Communication**: HTTP + WebSocket
- **Task Queue**: Asyncio (internal) / Celery (optional)

## 3. Directory Structure
```
/workspace
  /plan                  # Project plans and docs
  /backend               # FastAPI backend
    /app
      /api               # API routes
      /core              # Core logic (config, events)
      /models            # Database models (SQLite/SQLAlchemy)
      /services          # External services (LLM, ComfyUI, Kohya)
      /schemas           # Pydantic schemas
    /templates           # ComfyUI workflow JSONs
    /user_projects       # User data storage
    main.py              # Entry point
  /frontend              # Vue 3 frontend
  config.yaml            # Configuration
  README.md
  requirements.txt
```

## 4. Modules
### 4.1 Backend
- **Project Manager**: Handles project creation, file structure setup.
- **LLM Service**: Interface for Gemini/GPT for story expansion.
- **Image Gen Service**: Interface for Nano Banana / Mock.
- **Training Service**: Wrapper for Kohya_ss `train_network.py`.
- **ComfyUI Service**: WebSocket client for ComfyUI integration.
- **Socket Manager**: Broadcasts real-time logs to frontend.

### 4.2 Frontend
- **Wizard Layout**: 5-step navigation.
- **Step 1 (Project Setup)**: Form + Chat interface.
- **Step 2 (Asset Factory)**: Image Grid + Tag Editor.
- **Step 3 (Training Hub)**: Terminal Log Viewer.
- **Step 4 (Storyboard)**: Data Grid / Table Editor.
- **Step 5 (Production)**: Gallery + Progress.

## 5. Data Flow
1. User creates project -> Backend creates folder structure.
2. User configures story -> LLM generates outline -> Backend saves to `story_bible.json`.
3. User uploads ref image -> Backend triggers Nano Banana -> Images saved to `assets_raw`.
4. User cleans data -> Backend triggers WD14 -> Tags saved.
5. User triggers training -> Backend runs Kohya -> LoRA saved to `models`.
6. LLM generates storyboard -> Saved to JSON.
7. Production -> Backend sends job to ComfyUI -> Images saved to `outputs`.
