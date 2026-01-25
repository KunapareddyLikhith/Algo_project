# Online Judge Platform

## Status: Backend Complete ✅

### Built Features:
- Django REST API backend (11 endpoints)
- MySQL database with 4 models
- Docker-based code execution (Python, C++, Java, JavaScript)
- Admin panel for problem management
- Test case evaluation system
- User authentication ready

### Tech Stack:
- **Backend:** Django 5.2.10, Django REST Framework 3.16.1
- **Database:** MySQL 8.0 (PyMySQL connector)
- **Code Execution:** Docker 7.1.0
- **Language Support:** Python, C++, Java, JavaScript

### Setup Instructions:

#### Prerequisites:
- Python 3.11+
- MySQL 8.0
- Docker Desktop

#### Installation:
```bash
# Clone repository
git clone https://github.com/KunapareddyLikhith/Algo_project.git
cd Algo_project

# Create virtual environment
python -m venv venv
source venv/Scripts/activate  # Windows Git Bash
# OR
venv\Scripts\activate  # Windows CMD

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

### API Endpoints:

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/health/` | Health check |
| POST | `/api/register/` | User registration |
| POST | `/api/login/` | User login |
| GET | `/api/problems/` | List all problems |
| GET | `/api/problems/{id}/` | Get problem details |
| POST | `/api/submit/` | Submit code for evaluation |
| GET | `/api/submissions/` | User's submission history |
| GET | `/api/dashboard/` | User dashboard & stats |
| GET | `/api/leaderboard/` | Global leaderboard |

### Project Structure:
```
OnlineJudge/
├── oj_backend/          # Django project settings
├── problems/            # Main app
│   ├── models.py       # Database models
│   ├── views.py        # API views
│   ├── serializers.py  # DRF serializers
│   ├── urls.py         # URL routing
│   └── executor.py     # Docker code execution
├── users/              # User management app
├── manage.py           # Django management
└── requirements.txt    # Python dependencies
```

### Database Schema:

#### Models:
1. **CustomUser** - Extended user model with OJ features
2. **Problem** - Coding problems with difficulty, time/memory limits
3. **TestCase** - Input/output test cases for problems
4. **Solution** - User code submissions with verdicts

### Code Execution:
- Runs in isolated Docker containers
- Supports: Python 3.11, C++17, Java 11, Node.js 18
- Security: Network disabled, resource limits, sandboxed
- Verdicts: AC, WA, TLE, MLE, RE, CE

### Testing:
Access admin panel: `http://127.0.0.1:8000/admin`
Test API: Use Thunder Client or Postman

### Ready for DevOps Phase:
- [x] Backend APIs complete
- [x] Docker code execution working
- [ ] Dockerize entire application
- [ ] AWS deployment (EC2, RDS)
- [ ] CI/CD pipeline (GitHub Actions)
- [ ] NGINX load balancing
- [ ] Monitoring & logging

### Contributors:
- **Likhith Kunapareddy** - Full Stack Development
- **Swad** - DevOps & Cloud Infrastructure (Upcoming)
- **Shan** - Frontend (React.js) (Upcoming)
- **Har** - Integration & Testing (Upcoming)

### Next Phase:
Working with DevOps engineer to:
1. Containerize Django + React + MySQL
2. Deploy on AWS (EC2 + RDS)
3. Setup CI/CD with GitHub Actions
4. Configure monitoring & auto-scaling

---

**Last Updated:** January 25, 2026
**Status:** Backend Complete, Ready for Deployment
EOF
