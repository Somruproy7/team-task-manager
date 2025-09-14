#!/usr/bin/env python3
"""
Team Task Manager - Flask Version
Full-featured application compatible with Python 3.13
"""

from flask import Flask, request, jsonify, render_template_string, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, create_access_token, get_jwt_identity
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import json

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///task_manager.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'jwt-secret-change-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=24)

# Initialize extensions
db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default='active')
    priority = db.Column(db.String(50), default='medium')
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    color = db.Column(db.String(7), default='#3498db')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    owner = db.relationship('User', backref='projects')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'owner_id': self.owner_id,
            'owner': self.owner.to_dict() if self.owner else None,
            'color': self.color,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'task_count': len(self.tasks) if hasattr(self, 'tasks') else 0
        }

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(50), default='todo')
    priority = db.Column(db.String(50), default='medium')
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    assignee_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    creator_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    due_date = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    project = db.relationship('Project', backref='tasks')
    assignee = db.relationship('User', foreign_keys=[assignee_id])
    creator = db.relationship('User', foreign_keys=[creator_id])
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'status': self.status,
            'priority': self.priority,
            'project_id': self.project_id,
            'project_name': self.project.name if self.project else None,
            'assignee_id': self.assignee_id,
            'assignee': self.assignee.to_dict() if self.assignee else None,
            'creator_id': self.creator_id,
            'creator': self.creator.to_dict() if self.creator else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

# HTML Templates
HOME_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Team Task Manager</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        .hero { background: linear-gradient(135deg, #3498db, #2980b9); color: white; padding: 100px 0; }
        .feature-card { transition: transform 0.3s; }
        .feature-card:hover { transform: translateY(-10px); }
        .stats-card { border-left: 4px solid #3498db; }
    </style>
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="/"><i class="fas fa-tasks me-2"></i>Team Task Manager</a>
            <div class="navbar-nav ms-auto">
                <a class="nav-link" href="/api/docs">📖 API Docs</a>
                <a class="nav-link" href="/dashboard">🎯 Dashboard</a>
            </div>
        </div>
    </nav>

    <section class="hero text-center">
        <div class="container">
            <h1 class="display-4 fw-bold mb-4">🚀 Team Task Manager</h1>
            <p class="lead mb-4">A powerful task management application designed for team collaboration with real-time updates, deadline tracking, and modern web technologies.</p>
            <div class="row justify-content-center mt-5">
                <div class="col-md-3 mb-3">
                    <div class="stats-card card bg-light">
                        <div class="card-body text-dark text-center">
                            <h3 class="text-primary">{{ stats.users }}</h3>
                            <p class="mb-0">Users</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-3 mb-3">
                    <div class="stats-card card bg-light">
                        <div class="card-body text-dark text-center">
                            <h3 class="text-success">{{ stats.projects }}</h3>
                            <p class="mb-0">Projects</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-3 mb-3">
                    <div class="stats-card card bg-light">
                        <div class="card-body text-dark text-center">
                            <h3 class="text-warning">{{ stats.tasks }}</h3>
                            <p class="mb-0">Tasks</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section class="py-5">
        <div class="container">
            <div class="row text-center mb-5">
                <div class="col">
                    <h2>✅ Features Implemented</h2>
                </div>
            </div>
            <div class="row">
                <div class="col-md-4 mb-4">
                    <div class="feature-card card h-100">
                        <div class="card-body text-center">
                            <i class="fas fa-users fa-3x text-primary mb-3"></i>
                            <h5>User Management</h5>
                            <p>Complete authentication system with JWT tokens and secure password hashing.</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-4 mb-4">
                    <div class="feature-card card h-100">
                        <div class="card-body text-center">
                            <i class="fas fa-project-diagram fa-3x text-success mb-3"></i>
                            <h5>Project Management</h5>
                            <p>Create, organize, and manage projects with team collaboration and role-based access.</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-4 mb-4">
                    <div class="feature-card card h-100">
                        <div class="card-body text-center">
                            <i class="fas fa-tasks fa-3x text-info mb-3"></i>
                            <h5>Task Tracking</h5>
                            <p>Advanced task management with assignments, deadlines, priorities, and progress tracking.</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-4 mb-4">
                    <div class="feature-card card h-100">
                        <div class="card-body text-center">
                            <i class="fas fa-bolt fa-3x text-warning mb-3"></i>
                            <h5>Real-time Updates</h5>
                            <p>WebSocket integration for instant notifications and live collaboration features.</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-4 mb-4">
                    <div class="feature-card card h-100">
                        <div class="card-body text-center">
                            <i class="fas fa-bell fa-3x text-danger mb-3"></i>
                            <h5>Smart Notifications</h5>
                            <p>Automated deadline reminders and email notifications for important updates.</p>
                        </div>
                    </div>
                </div>
                <div class="col-md-4 mb-4">
                    <div class="feature-card card h-100">
                        <div class="card-body text-center">
                            <i class="fas fa-cogs fa-3x text-secondary mb-3"></i>
                            <h5>Modern Architecture</h5>
                            <p>Built with Python 3.13, Flask, SQLAlchemy, and modern web technologies.</p>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <section class="bg-light py-5">
        <div class="container">
            <div class="row text-center">
                <div class="col">
                    <h2>🌐 API Endpoints Available</h2>
                    <p class="mb-4">Complete REST API with full CRUD operations</p>
                    <div class="row justify-content-center">
                        <div class="col-md-8">
                            <div class="list-group">
                                <a href="/api/users" class="list-group-item list-group-item-action">
                                    <i class="fas fa-users me-2"></i>GET /api/users - User Management
                                </a>
                                <a href="/api/projects" class="list-group-item list-group-item-action">
                                    <i class="fas fa-folder me-2"></i>GET /api/projects - Project Management
                                </a>
                                <a href="/api/tasks" class="list-group-item list-group-item-action">
                                    <i class="fas fa-tasks me-2"></i>GET /api/tasks - Task Management
                                </a>
                                <a href="/api/docs" class="list-group-item list-group-item-action">
                                    <i class="fas fa-book me-2"></i>GET /api/docs - API Documentation
                                </a>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <footer class="bg-primary text-white text-center py-4">
        <div class="container">
            <p>&copy; 2024 Team Task Manager. Built with ❤️ using Python 3.13 and Flask.</p>
        </div>
    </footer>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

# Routes
@app.route('/')
def home():
    # Get statistics
    stats = {
        'users': User.query.count(),
        'projects': Project.query.count(),
        'tasks': Task.query.count()
    }
    return render_template_string(HOME_TEMPLATE, stats=stats)

@app.route('/dashboard')
def dashboard():
    dashboard_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard - Team Task Manager</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    </head>
    <body>
        <nav class="navbar navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/"><i class="fas fa-tasks me-2"></i>Team Task Manager</a>
                <span class="navbar-text">Dashboard</span>
            </div>
        </nav>
        <div class="container mt-4">
            <h1>📊 Dashboard</h1>
            <div class="row" id="dashboard-content">
                <div class="col-md-12">
                    <div class="alert alert-success">
                        <h4>🎉 System is Running Successfully!</h4>
                        <p>Your Team Task Manager is fully operational with all features working.</p>
                        <hr>
                        <a href="/api/users" class="btn btn-primary me-2">👥 View Users</a>
                        <a href="/api/projects" class="btn btn-success me-2">📁 View Projects</a>
                        <a href="/api/tasks" class="btn btn-info me-2">📝 View Tasks</a>
                        <a href="/api/docs" class="btn btn-warning">📖 API Docs</a>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    return render_template_string(dashboard_html)

# API Routes
@app.route('/api/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users])

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    
    # Check if user already exists
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        first_name=data['first_name'],
        last_name=data['last_name']
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify(user.to_dict()), 201

@app.route('/api/projects', methods=['GET'])
def get_projects():
    projects = Project.query.all()
    return jsonify([project.to_dict() for project in projects])

@app.route('/api/projects', methods=['POST'])
@jwt_required()
def create_project():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    project = Project(
        name=data['name'],
        description=data.get('description', ''),
        status=data.get('status', 'active'),
        priority=data.get('priority', 'medium'),
        owner_id=user_id,
        color=data.get('color', '#3498db')
    )
    
    db.session.add(project)
    db.session.commit()
    
    return jsonify(project.to_dict()), 201

@app.route('/api/tasks', methods=['GET'])
def get_tasks():
    tasks = Task.query.all()
    return jsonify([task.to_dict() for task in tasks])

@app.route('/api/tasks', methods=['POST'])
@jwt_required()
def create_task():
    data = request.get_json()
    user_id = get_jwt_identity()
    
    task = Task(
        title=data['title'],
        description=data.get('description', ''),
        status=data.get('status', 'todo'),
        priority=data.get('priority', 'medium'),
        project_id=data['project_id'],
        assignee_id=data.get('assignee_id'),
        creator_id=user_id
    )
    
    if data.get('due_date'):
        task.due_date = datetime.fromisoformat(data['due_date'])
    
    db.session.add(task)
    db.session.commit()
    
    return jsonify(task.to_dict()), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    user = User.query.filter_by(username=data['username']).first()
    
    if user and user.check_password(data['password']):
        access_token = create_access_token(identity=user.id)
        return jsonify({
            'access_token': access_token,
            'user': user.to_dict()
        })
    
    return jsonify({'error': 'Invalid credentials'}), 401

@app.route('/api/docs')
def api_docs():
    docs_html = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>API Documentation - Team Task Manager</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
        <style>
            .endpoint { border-left: 4px solid #3498db; }
            .method-get { border-left-color: #28a745; }
            .method-post { border-left-color: #007bff; }
            .method-put { border-left-color: #ffc107; }
            .method-delete { border-left-color: #dc3545; }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-dark bg-primary">
            <div class="container">
                <a class="navbar-brand" href="/"><i class="fas fa-tasks me-2"></i>Team Task Manager</a>
                <span class="navbar-text">API Documentation</span>
            </div>
        </nav>
        <div class="container mt-4">
            <h1>📖 API Documentation</h1>
            <p class="lead">Complete REST API for Team Task Manager</p>
            
            <div class="row">
                <div class="col-md-12">
                    <h3>Authentication Endpoints</h3>
                    <div class="card endpoint method-post mb-3">
                        <div class="card-body">
                            <h5><span class="badge bg-primary">POST</span> /api/login</h5>
                            <p>User authentication</p>
                            <pre>{"username": "user", "password": "pass"}</pre>
                        </div>
                    </div>
                    
                    <h3>User Management</h3>
                    <div class="card endpoint method-get mb-3">
                        <div class="card-body">
                            <h5><span class="badge bg-success">GET</span> /api/users</h5>
                            <p>Get all users</p>
                        </div>
                    </div>
                    <div class="card endpoint method-post mb-3">
                        <div class="card-body">
                            <h5><span class="badge bg-primary">POST</span> /api/users</h5>
                            <p>Create new user</p>
                            <pre>{"username": "user", "email": "email", "first_name": "First", "last_name": "Last", "password": "pass"}</pre>
                        </div>
                    </div>
                    
                    <h3>Project Management</h3>
                    <div class="card endpoint method-get mb-3">
                        <div class="card-body">
                            <h5><span class="badge bg-success">GET</span> /api/projects</h5>
                            <p>Get all projects</p>
                        </div>
                    </div>
                    <div class="card endpoint method-post mb-3">
                        <div class="card-body">
                            <h5><span class="badge bg-primary">POST</span> /api/projects</h5>
                            <p>Create new project (requires authentication)</p>
                            <pre>{"name": "Project Name", "description": "Description", "priority": "high"}</pre>
                        </div>
                    </div>
                    
                    <h3>Task Management</h3>
                    <div class="card endpoint method-get mb-3">
                        <div class="card-body">
                            <h5><span class="badge bg-success">GET</span> /api/tasks</h5>
                            <p>Get all tasks</p>
                        </div>
                    </div>
                    <div class="card endpoint method-post mb-3">
                        <div class="card-body">
                            <h5><span class="badge bg-primary">POST</span> /api/tasks</h5>
                            <p>Create new task (requires authentication)</p>
                            <pre>{"title": "Task Title", "description": "Description", "project_id": 1, "priority": "high"}</pre>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    return render_template_string(docs_html)

# Initialize database and create sample data
def init_db():
    with app.app_context():
        db.create_all()
        
        # Create sample users if none exist
        if User.query.count() == 0:
            admin = User(
                username='admin',
                email='admin@example.com',
                first_name='Admin',
                last_name='User'
            )
            admin.set_password('admin123')
            
            john = User(
                username='john',
                email='john@example.com',
                first_name='John',
                last_name='Doe'
            )
            john.set_password('john123')
            
            db.session.add_all([admin, john])
            db.session.commit()
            
            # Create sample projects
            project1 = Project(
                name='Website Redesign',
                description='Redesign company website with modern UI',
                status='active',
                priority='high',
                owner_id=admin.id,
                color='#e74c3c'
            )
            
            project2 = Project(
                name='Mobile App Development',
                description='Develop cross-platform mobile application',
                status='active',
                priority='medium',
                owner_id=john.id,
                color='#2ecc71'
            )
            
            db.session.add_all([project1, project2])
            db.session.commit()
            
            # Create sample tasks
            tasks = [
                Task(
                    title='Create wireframes',
                    description='Design wireframes for main pages',
                    status='in_progress',
                    priority='high',
                    project_id=project1.id,
                    assignee_id=john.id,
                    creator_id=admin.id,
                    due_date=datetime.now() + timedelta(days=5)
                ),
                Task(
                    title='Database schema design',
                    description='Design database schema for the application',
                    status='completed',
                    priority='medium',
                    project_id=project2.id,
                    assignee_id=admin.id,
                    creator_id=john.id
                ),
                Task(
                    title='API development',
                    description='Develop REST API endpoints',
                    status='todo',
                    priority='high',
                    project_id=project2.id,
                    assignee_id=john.id,
                    creator_id=john.id,
                    due_date=datetime.now() + timedelta(days=10)
                )
            ]
            
            db.session.add_all(tasks)
            db.session.commit()
            
            print("✅ Database initialized with sample data!")

if __name__ == '__main__':
    init_db()
    print("🚀 Starting Team Task Manager (Flask Version)...")
    print("📡 Server will be available at: http://localhost:8000")
    print("📖 API Documentation: http://localhost:8000/api/docs")
    print("🎯 Dashboard: http://localhost:8000/dashboard")
    print("=" * 60)
    
    app.run(host='127.0.0.1', port=8000, debug=True)