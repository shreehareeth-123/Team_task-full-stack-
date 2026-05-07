# 📌 TaskFlow — Team Task Manager (Full-Stack)

A full-stack web app for managing team projects and tasks with role-based access control.

**Tech Stack:** FastAPI · PostgreSQL · SQLAlchemy · JWT Auth · Vanilla JS

---

## 🚀 Key Features

- **Authentication** — Signup/Login with JWT tokens
- **Role-Based Access** — Admin (global) and Member roles per project
- **Project Management** — Create, edit, delete, archive projects
- **Team Management** — Add/remove members, assign project-level roles
- **Task Tracking** — Kanban board (Todo → In Progress → Review → Done)
- **Dashboard** — Stats, recent tasks, overdue tasks overview
- **Deployment** — Railway-ready single-service setup

---

## 🗂️ Project Structure

```
taskmanager/
├── main.py                  # FastAPI app entry point
├── requirements.txt
├── Procfile                 # Railway deploy command
├── railway.toml
├── .env.example
├── frontend/
│   └── index.html           # Full SPA (served by FastAPI)
└── backend/
    ├── core/
    │   ├── config.py        # Settings (pydantic-settings)
    │   ├── database.py      # SQLAlchemy engine & session
    │   └── security.py      # JWT + password hashing
    ├── models/
    │   ├── user.py          # User model (admin/member role)
    │   ├── project.py       # Project + ProjectMember models
    │   └── task.py          # Task model
    ├── schemas/
    │   ├── user.py          # Pydantic schemas
    │   ├── project.py
    │   └── task.py
    └── routers/
        ├── auth.py          # /api/auth/*
        ├── projects.py      # /api/projects/*
        └── tasks.py         # /api/projects/{id}/tasks/* + /api/dashboard/
```

---

## ⚙️ Local Setup

### 1. Clone & install dependencies
```bash
git clone <your-repo-url>
cd taskmanager
pip install -r requirements.txt
```

### 2. Set up PostgreSQL
```bash
# Create a database
createdb taskmanager
```

### 3. Configure environment
```bash
cp .env.example .env
# Edit .env with your database URL and secret key
```

**.env file:**
```
DATABASE_URL=postgresql://postgres:password@localhost:5432/taskmanager
SECRET_KEY=your-super-secret-key-change-in-production-min-32-chars
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

### 4. Run the app
```bash
uvicorn main:app --reload
```

Visit: http://localhost:8000

API Docs: http://localhost:8000/docs

---

## 🌐 Deploy to Railway

### Step 1 — Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-github-repo>
git push -u origin main
```

### Step 2 — Create Railway project
1. Go to [railway.app](https://railway.app) → New Project
2. Select **Deploy from GitHub repo** → choose your repo
3. Railway auto-detects Python/Nixpacks

### Step 3 — Add PostgreSQL
1. In your Railway project → **+ New** → **Database** → **PostgreSQL**
2. Railway auto-sets `DATABASE_URL` env variable

### Step 4 — Set environment variables
In Railway project settings → **Variables**, add:
```
SECRET_KEY=your-random-secret-key-at-least-32-characters
```
(DATABASE_URL is auto-provided by Railway's PostgreSQL plugin)

### Step 5 — Deploy
Railway will auto-deploy on every push to main.

---

## 📡 API Endpoints

### Auth
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/auth/signup` | Register new user |
| POST | `/api/auth/login` | Login (returns JWT) |
| GET | `/api/auth/me` | Get current user |
| PUT | `/api/auth/me` | Update profile |
| GET | `/api/auth/users` | List all users |

### Projects
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/projects/` | List accessible projects |
| POST | `/api/projects/` | Create project |
| GET | `/api/projects/{id}` | Get project details |
| PUT | `/api/projects/{id}` | Update project |
| DELETE | `/api/projects/{id}` | Delete project |
| POST | `/api/projects/{id}/members` | Add member |
| DELETE | `/api/projects/{id}/members/{uid}` | Remove member |

### Tasks
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/projects/{id}/tasks` | List tasks |
| POST | `/api/projects/{id}/tasks` | Create task |
| GET | `/api/projects/{id}/tasks/{tid}` | Get task |
| PUT | `/api/projects/{id}/tasks/{tid}` | Update task |
| DELETE | `/api/projects/{id}/tasks/{tid}` | Delete task |

### Dashboard
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard/` | Get stats & summary |

---

## 🔐 Role-Based Access Control

### Global Roles (User level)
| Role | Capabilities |
|------|-------------|
| **Admin** | Full access to all projects and tasks |
| **Member** | Access only to projects they belong to |

### Project-Level Roles (ProjectMember)
| Role | Capabilities |
|------|-------------|
| **admin** | Manage project, members, and all tasks |
| **member** | View project, create and update tasks |

---

## 📹 Demo Video Outline (2–5 min)

1. Show signup as Admin and as Member
2. Admin creates a project
3. Admin adds a Member to the project
4. Member logs in, views project, creates tasks
5. Demonstrate Kanban board — move tasks through statuses
6. Show overdue tasks on dashboard
7. Admin edits/deletes project

---

## 📦 Submission Checklist

- [x] Live URL (Railway deployment)
- [x] GitHub repository
- [x] README (this file)
- [ ] 2–5 min demo video
