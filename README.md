# Online Judge Platform

[![Django](https://img.shields.io/badge/Django-5.2-green.svg)](https://www.djangoproject.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-blue.svg)](https://www.docker.com/)
[![MySQL](https://img.shields.io/badge/MySQL-8.0-orange.svg)](https://www.mysql.com/)
[![Python](https://img.shields.io/badge/Python-3.11-yellow.svg)](https://www.python.org/)

A full-stack competitive programming platform with automated code evaluation, built with Django and Docker.

## 🚀 Features

### Core Functionality
- ✅ **Multi-language Support**: Python, C++, Java, JavaScript
- ✅ **Docker Isolation**: Secure code execution in isolated containers
- ✅ **Real-time Evaluation**: Automated test case validation
- ✅ **User Management**: Registration, authentication, profiles
- ✅ **Problem Management**: CRUD operations via admin panel
- ✅ **Leaderboard**: Track top performers
- ✅ **Dashboard**: User statistics and submission history

### Technical Features
- ✅ RESTful API with 11 endpoints
- ✅ Containerized with Docker Compose
- ✅ MySQL database with proper relationships
- ✅ Admin panel for content management
- ✅ Test case management system
- ✅ Multiple verdict types (AC, WA, TLE, RE, CE)

## 🏗️ Architecture

**Type**: Monolithic Architecture

**Why Monolithic?**
- Faster development and testing
- Easier deployment for small-medium scale
- Single codebase maintenance
- Suitable for learning and portfolio projects

### Tech Stack

**Backend:**
- Django 5.2.10
- Django REST Framework 3.16.1
- PyMySQL 1.1.2

**Database:**
- MySQL 8.0

**Code Execution:**
- Docker 7.1.0
- Python 3.11-slim base image

**Deployment:**
- Docker Compose
- AWS EC2 (planned)
- AWS RDS (planned)

## 📦 Installation

### Prerequisites
- Python 3.11+
- Docker Desktop
- MySQL 8.0 (for local dev)
- Git

### Local Development (Without Docker)

```bash
# Clone repository
git clone https://github.com/KunapareddyLikhith/Algo_project.git
cd Algo_project

# Create virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows Git Bash

# Install dependencies
pip install -r requirements.txt

# Setup MySQL database
mysql -u root -p
CREATE DATABASE online_judge;
exit;

# Update database password in oj_backend/settings.py

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run development server
python manage.py runserver
```

### Docker Deployment (Recommended)

```bash
# Clone repository
git clone https://github.com/KunapareddyLikhith/Algo_project.git
cd Algo_project

# Start containers
docker-compose up --build

# Create superuser (in new terminal)
docker exec -it oj_backend python manage.py createsuperuser

# Access application
# http://localhost:8000/admin
# http://localhost:8000/api/health/
```

## 🔌 API Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/health/` | Health check | No |
| POST | `/api/register/` | User registration | No |
| POST | `/api/login/` | User login | No |
| POST | `/api/logout/` | User logout | Yes |
| GET | `/api/problems/` | List all problems | No |
| GET | `/api/problems/{id}/` | Problem details | No |
| POST | `/api/submit/` | Submit code | No* |
| GET | `/api/submissions/` | User submissions | Yes |
| GET | `/api/dashboard/` | User dashboard | Yes |
| GET | `/api/leaderboard/` | Global leaderboard | No |

*Currently set to `AllowAny` for testing

## 🗄️ Database Schema

### Models

**1. CustomUser**
- Extended Django user model
- Fields: username, email, full_name, date_of_birth
- Methods: get_problems_solved_count(), get_accuracy()

**2. Problem**
- Fields: name, code, statement, difficulty, time_limit, memory_limit
- Relations: Many-to-Many with Users (solved_by)
- Methods: get_acceptance_rate()

**3. TestCase**
- Fields: input_data, expected_output, is_sample
- Relations: Foreign Key to Problem

**4. Solution**
- Fields: code, language, verdict, runtime, memory_used
- Relations: Foreign Key to Problem and User
- Verdicts: AC, WA, TLE, MLE, RE, CE, PENDING

## 🐳 Docker Configuration

### Services

**1. MySQL Database (`db`)**
- Image: mysql:8.0
- Port: 3306
- Volume: mysql_data (persistent storage)
- Health check: mysqladmin ping

**2. Django Backend (`web`)**
- Build: Custom Dockerfile
- Port: 8000
- Depends on: db (with health check)
- Auto-migration on startup

### Docker Commands

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up --build

# Execute commands in container
docker exec -it oj_backend python manage.py <command>

# Access MySQL
docker exec -it oj_mysql mysql -u root -p
```

## 🔒 Code Execution Security

### Docker Isolation
- Runs in isolated containers
- Network disabled
- Resource limits (CPU, Memory)
- Time limits enforced
- Non-root user execution
- Read-only file system

### Verdict System
- **AC (Accepted)**: All test cases passed
- **WA (Wrong Answer)**: Output mismatch
- **TLE (Time Limit Exceeded)**: Exceeded time limit
- **MLE (Memory Limit Exceeded)**: Exceeded memory limit
- **RE (Runtime Error)**: Code crashed
- **CE (Compilation Error)**: Failed to compile

## 📊 Project Structure

```
OnlineJudge/
├── oj_backend/              # Django project
│   ├── settings.py          # Configuration
│   ├── urls.py              # Main URL routing
│   └── __init__.py          # PyMySQL config
├── problems/                # Main application
│   ├── models.py            # Database models
│   ├── views.py             # API views
│   ├── serializers.py       # DRF serializers
│   ├── urls.py              # API routes
│   ├── executor.py          # Docker code executor
│   └── admin.py             # Admin configuration
├── users/                   # User management
├── Dockerfile               # Django container config
├── docker-compose.yml       # Multi-container setup
├── requirements.txt         # Python dependencies
└── README.md
```

## 🧪 Testing

### Using Thunder Client / Postman

**1. Health Check:**
```bash
GET http://localhost:8000/api/health/
```

**2. List Problems:**
```bash
GET http://localhost:8000/api/problems/
```

**3. Submit Code:**
```bash
POST http://localhost:8000/api/submit/
Content-Type: application/json

{
  "problem": 1,
  "language": "PYTHON",
  "code": "nums = list(map(int, input().split()))\ntarget = int(input())\nfor i in range(len(nums)):\n    for j in range(i+1, len(nums)):\n        if nums[i] + nums[j] == target:\n            print([i, j])\n            break"
}
```

## 🚀 Deployment (Planned)

### AWS Free Tier Architecture
```
AWS Cloud
├── EC2 Instance (Django + Docker)
├── RDS MySQL (Database)
├── S3 (Static files)
└── CloudWatch (Monitoring)
```

### CI/CD Pipeline (GitHub Actions)
- Automated testing
- Docker image build
- AWS deployment
- Health checks

## 📈 Future Enhancements

- [ ] React frontend
- [ ] WebSocket for real-time updates
- [ ] Code editor with syntax highlighting
- [ ] Contest mode
- [ ] Plagiarism detection (MOSS)
- [ ] Discussion forum
- [ ] Email notifications
- [ ] Rating system (like Codeforces)


## 📝 License
This project is for educational purposes.

## 🙏 Acknowledgments

- Inspired by platforms like LeetCode, CodeChef, and Codeforces
- Built as part of a learning project
- Special thanks to instructors and mentors of Algo University

---

**Status**: Backend Complete | Docker Containerized | Ready for AWS Deployment

**Last Updated**: January 2026
EOF
