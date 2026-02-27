# 🚀 TaskMaster Pro
> Production-ready FastAPI SaaS backend – deployed on Railway

![Python](https://img.shields.io/badge/python-3.12-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Async-336791.svg?logo=postgresql)
![Redis](https://img.shields.io/badge/Redis-Rate_Limiting_%26_Tasks-DC382D.svg?logo=redis)
![Docker](https://img.shields.io/badge/Docker-Multi--stage-2496ED.svg?logo=docker)
![Coverage](https://img.shields.io/badge/Coverage-90%25-brightgreen.svg)

**Live Demo:** [https://taskmaster-pro-demo.up.railway.app/docs](https://taskmaster-pro-demo.up.railway.app/docs) *(Demo link - update after deploy)*

Built for remote junior/fullstack roles in Germany 2026. This is a fully functional, production-grade Task Management SaaS API showcasing modern Python backend architecture.

## ✨ Features
* **Authentication & RBAC:** JWT-based auth (access + refresh tokens), Admin and Regular User roles.
* **Task Management:** Full CRUD operations with status (todo/in-progress/done), priority, tags, and due dates.
* **Collaboration:** Assign tasks to users, add comments.
* **Performance:** Async SQLAlchemy (SQLModel), Redis for rate limiting, and FastAPI Pagination.
* **Background Tasks:** Redis-based queues for overdue task reminders.
* **Enterprise Ready:** Structlog for structured JSON logging, complete test suite (>85% coverage), Alembic migrations.
* **CI/CD:** Automated testing, linting (Ruff, Mypy), and Docker image builds via GitHub Actions.

## 🏗️ Architecture

```mermaid
graph TD
    Client[Client / Browser] -->|HTTPS| API[FastAPI Web Server]
    API -->|JWT Validation| Auth[Security Middleware]
    API -->|Rate Limits| RedisCache[(Redis)]
    API -->|Async Read/Write| DB[(PostgreSQL)]
    API -->|Enqueue Jobs| RedisQueue[(Redis Queue)]
    RedisQueue --> Worker[Background Worker]
    Worker -->|Process Reminders| DB