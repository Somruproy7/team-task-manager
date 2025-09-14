# Team Task Manager

A powerful task management application designed for team collaboration. Features real-time updates, deadline tracking, project organization, and team communication tools built with modern web technologies for optimal performance.

## 🚀 Features

- **User Authentication**: JWT-based authentication with user registration and login
- **Project Management**: Create, update, and organize projects with team collaboration
- **Task Management**: Create tasks, assign to team members, track progress
- **Real-time Updates**: WebSocket-based real-time notifications and updates
- **Deadline Tracking**: Automated deadline monitoring and notifications
- **Team Collaboration**: Role-based access control and team management
- **Modern UI**: Responsive web interface built with Bootstrap and modern JavaScript
- **Email Notifications**: Automated email notifications for important events
- **Background Tasks**: Celery-based background job processing

## 🛠️ Tech Stack

- **Backend**: FastAPI (Python)
- **Database**: SQLAlchemy with SQLite (easily configurable for PostgreSQL/MySQL)
- **Real-time**: WebSockets
- **Task Queue**: Celery with Redis
- **Authentication**: JWT tokens with bcrypt password hashing
- **Frontend**: HTML5, Bootstrap 5, JavaScript (ES6+)
- **Testing**: Pytest with test fixtures

## 📋 Requirements

- Python 3.8+
- Redis (for Celery background tasks)
- SMTP server (optional, for email notifications)

## 🏗️ Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd team-task-manager
   ```

2. **Create and activate virtual environment**:
   ```bash
   python -m venv venv
   
   # On Windows
   venv\\Scripts\\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**:
   Copy `.env` file and update the settings:
   ```bash
   # Database
   DATABASE_URL=sqlite:///./task_manager.db
   
   # Security
   SECRET_KEY=your-secret-key-change-this-in-production
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   
   # Redis for caching and celery
   REDIS_URL=redis://localhost:6379/0
   
   # Email (optional)
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   EMAIL_USERNAME=your-email@gmail.com
   EMAIL_PASSWORD=your-app-password
   
   # Application
   DEBUG=True
   HOST=0.0.0.0
   PORT=8000
   ```

5. **Start Redis server** (required for background tasks):
   ```bash
   redis-server
   ```

## 🚀 Running the Application

```bash
# Install dependencies
pip install -r requirements.txt

# Run the Flask application
python flask_app.py
```

The application will be available at:
- **Main Application**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Alternative API Docs**: http://localhost:8000/redoc

## 🔧 Running Background Tasks

To enable deadline tracking and notifications, start the Celery worker:

```bash
# Start Celery worker
celery -A app.core.celery_app worker --loglevel=info

# Start Celery beat (scheduler) in another terminal
celery -A app.core.celery_app beat --loglevel=info
```

## 🧪 Testing

Run the test suite:

```bash
# Run all tests
pytest

# Run tests with coverage
pytest --cov=app

# Run specific test file
pytest tests/test_auth.py

# Run tests in verbose mode
pytest -v
```

## 📖 Usage

### 1. User Registration and Login
- Navigate to http://localhost:8000
- Click "Sign Up" to create a new account
- Or click "Sign In" if you already have an account

### 2. Dashboard
- After login, you'll be redirected to the dashboard
- View your projects, tasks, and statistics
- Create new projects using the "New Project" button

### 3. Project Management
- Create projects with descriptions, deadlines, and priorities
- Invite team members to collaborate
- Organize tasks within projects

### 4. Real-time Features
- Receive real-time notifications for task assignments
- Get deadline reminders and overdue notifications
- See live updates when team members make changes

## 📁 Project Structure

```
team-task-manager/
├── app/
│   ├── api/              # API endpoints
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── projects.py   # Project endpoints
│   │   └── websocket.py  # WebSocket endpoints
│   ├── core/             # Core functionality
│   │   ├── auth.py       # Authentication helpers
│   │   ├── config.py     # Configuration settings
│   │   ├── database.py   # Database setup
│   │   ├── security.py   # Security utilities
│   │   ├── websocket.py  # WebSocket manager
│   │   └── celery_app.py # Celery configuration
│   ├── models/           # Database models
│   │   ├── user.py       # User model
│   │   ├── project.py    # Project model
│   │   ├── task.py       # Task model
│   │   ├── team.py       # Team models
│   │   ├── notification.py # Notification model
│   │   └── comment.py    # Comment models
│   ├── schemas/          # Pydantic schemas
│   │   ├── user.py       # User schemas
│   │   ├── project.py    # Project schemas
│   │   └── task.py       # Task schemas
│   ├── services/         # Business logic
│   │   ├── user_service.py        # User operations
│   │   ├── project_service.py     # Project operations
│   │   └── notification_service.py # Notification tasks
│   ├── static/           # Static files
│   │   ├── css/          # Stylesheets
│   │   ├── js/           # JavaScript files
│   │   └── images/       # Images
│   ├── templates/        # HTML templates
│   └── main.py           # FastAPI application
├── tests/                # Test files
│   ├── conftest.py       # Test configuration
│   └── test_auth.py      # Authentication tests
├── requirements.txt      # Python dependencies
├── run.py               # Application runner
├── .env                 # Environment variables
└── README.md           # This file
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | Database connection string | `sqlite:///./task_manager.db` |
| `SECRET_KEY` | JWT secret key | Required |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `SMTP_SERVER` | Email server for notifications | Optional |
| `DEBUG` | Enable debug mode | `True` |
| `HOST` | Server host | `0.0.0.0` |
| `PORT` | Server port | `8000` |

### Database Configuration

By default, the application uses SQLite. To use PostgreSQL or MySQL:

1. Update `DATABASE_URL` in `.env`:
   ```
   # PostgreSQL
   DATABASE_URL=postgresql://user:password@localhost/task_manager
   
   # MySQL
   DATABASE_URL=mysql://user:password@localhost/task_manager
   ```

2. Install the appropriate database driver:
   ```bash
   # For PostgreSQL
   pip install psycopg2-binary
   
   # For MySQL
   pip install pymysql
   ```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass (`pytest`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## 📝 API Documentation

The API documentation is automatically generated and available at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user
- `GET /api/projects/` - List user projects
- `POST /api/projects/` - Create new project
- `GET /api/projects/{id}` - Get project details
- `WS /api/ws/connect` - WebSocket connection

## 🐛 Troubleshooting

### Common Issues

1. **Database connection errors**:
   - Ensure the database file is writable
   - Check DATABASE_URL in .env file

2. **Redis connection errors**:
   - Make sure Redis server is running
   - Verify REDIS_URL configuration

3. **Email notifications not working**:
   - Check SMTP server settings
   - Ensure email credentials are correct
   - Verify firewall/network settings

4. **WebSocket connection issues**:
   - Check browser console for errors
   - Ensure the token is valid
   - Verify WebSocket URL

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- SQLAlchemy for robust database ORM
- Bootstrap for the UI components
- Celery for background task processing
- All the open-source libraries that make this project possible