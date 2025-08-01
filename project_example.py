"""
FastAPI - Complete Project Example
=================================

This file demonstrates a complete FastAPI application that combines
all the concepts from the tutorial into a practical example:
- Task Management API
- Authentication & Authorization
- Data Validation
- Error Handling
- Dependencies
- Response Models
- Status Codes

Run with: uvicorn project_example:app --reload
"""

from fastapi import FastAPI, HTTPException, Depends, status, Query, Path
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from enum import Enum
import hashlib
import uuid

# =============================================================================
# APP CONFIGURATION
# =============================================================================

app = FastAPI(
    title="Task Management API",
    description="""
    A complete task management system demonstrating FastAPI best practices.
    
    Features:
    * **Authentication**: JWT-like token authentication
    * **User Management**: User registration and profile management
    * **Task Management**: CRUD operations for tasks
    * **Project Organization**: Group tasks into projects
    * **Role-based Access**: Different permissions for different user roles
    * **Data Validation**: Comprehensive input validation
    * **Error Handling**: Structured error responses
    """,
    version="1.0.0",
    contact={
        "name": "API Support",
        "email": "support@taskapi.com",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================================================================
# ENUMS AND CONSTANTS
# =============================================================================

class UserRole(str, Enum):
    admin = "admin"
    manager = "manager" 
    developer = "developer"
    viewer = "viewer"

class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    review = "review"
    done = "done"

class TaskPriority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"

class ProjectStatus(str, Enum):
    planning = "planning"
    active = "active"
    on_hold = "on_hold"
    completed = "completed"
    cancelled = "cancelled"

# =============================================================================
# DATA MODELS
# =============================================================================

class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50, regex="^[a-zA-Z0-9_]+$")
    email: str = Field(..., regex=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    full_name: str = Field(..., min_length=1, max_length=100)
    role: UserRole = UserRole.developer

class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=100)
    
    @validator('password')
    def validate_password_strength(cls, v):
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not any(c.islower() for c in v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not any(c.isdigit() for c in v):
            raise ValueError('Password must contain at least one digit')
        return v

class UserResponse(UserBase):
    id: int
    created_at: datetime
    last_login: Optional[datetime] = None
    is_active: bool = True

class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[str] = Field(None, regex=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    role: Optional[UserRole] = None

class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: ProjectStatus = ProjectStatus.planning
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class ProjectCreate(ProjectBase):
    pass

class ProjectResponse(ProjectBase):
    id: int
    created_at: datetime
    created_by: int
    task_count: int = 0
    completed_task_count: int = 0

class ProjectUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[ProjectStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class TaskBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: TaskStatus = TaskStatus.todo
    priority: TaskPriority = TaskPriority.medium
    project_id: Optional[int] = None
    assigned_to: Optional[int] = None
    due_date: Optional[datetime] = None
    estimated_hours: Optional[float] = Field(None, gt=0, le=1000)

class TaskCreate(TaskBase):
    pass

class TaskResponse(TaskBase):
    id: int
    created_at: datetime
    created_by: int
    updated_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

class TaskUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    assigned_to: Optional[int] = None
    due_date: Optional[datetime] = None
    estimated_hours: Optional[float] = Field(None, gt=0, le=1000)

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

# =============================================================================
# IN-MEMORY DATABASE (In production, use SQLAlchemy/MongoDB/etc.)
# =============================================================================

users_db: Dict[int, Dict] = {}
projects_db: Dict[int, Dict] = {}
tasks_db: Dict[int, Dict] = {}
tokens_db: Dict[str, Dict] = {}

# Create some sample data
def init_sample_data():
    # Sample users
    users_db[1] = {
        "id": 1,
        "username": "admin",
        "email": "admin@example.com",
        "full_name": "System Administrator",
        "role": "admin",
        "password_hash": hashlib.sha256("AdminPass123!".encode()).hexdigest(),
        "created_at": datetime.now(),
        "last_login": None,
        "is_active": True
    }
    
    users_db[2] = {
        "id": 2,
        "username": "manager1",
        "email": "manager@example.com",
        "full_name": "Project Manager",
        "role": "manager",
        "password_hash": hashlib.sha256("ManagerPass123!".encode()).hexdigest(),
        "created_at": datetime.now(),
        "last_login": None,
        "is_active": True
    }
    
    users_db[3] = {
        "id": 3,
        "username": "dev1",
        "email": "developer@example.com",
        "full_name": "Senior Developer",
        "role": "developer",
        "password_hash": hashlib.sha256("DevPass123!".encode()).hexdigest(),
        "created_at": datetime.now(),
        "last_login": None,
        "is_active": True
    }
    
    # Sample projects
    projects_db[1] = {
        "id": 1,
        "name": "Website Redesign",
        "description": "Complete redesign of company website",
        "status": "active",
        "created_at": datetime.now(),
        "created_by": 2,
        "start_date": datetime.now(),
        "end_date": datetime.now() + timedelta(days=90)
    }
    
    # Sample tasks
    tasks_db[1] = {
        "id": 1,
        "title": "Setup project environment",
        "description": "Configure development environment and tools",
        "status": "done",
        "priority": "high",
        "project_id": 1,
        "assigned_to": 3,
        "created_by": 2,
        "created_at": datetime.now() - timedelta(days=5),
        "updated_at": datetime.now() - timedelta(days=2),
        "completed_at": datetime.now() - timedelta(days=2),
        "due_date": datetime.now() + timedelta(days=7),
        "estimated_hours": 8.0
    }
    
    tasks_db[2] = {
        "id": 2,
        "title": "Design wireframes",
        "description": "Create wireframes for main pages",
        "status": "in_progress",
        "priority": "medium",
        "project_id": 1,
        "assigned_to": 3,
        "created_by": 2,
        "created_at": datetime.now() - timedelta(days=3),
        "updated_at": datetime.now() - timedelta(days=1),
        "completed_at": None,
        "due_date": datetime.now() + timedelta(days=10),
        "estimated_hours": 16.0
    }

# Initialize sample data
init_sample_data()

# =============================================================================
# CUSTOM EXCEPTIONS
# =============================================================================

class AuthenticationError(HTTPException):
    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail)

class PermissionDeniedError(HTTPException):
    def __init__(self, detail: str = "Permission denied"):
        super().__init__(status_code=status.HTTP_403_FORBIDDEN, detail=detail)

class NotFoundError(HTTPException):
    def __init__(self, resource: str, resource_id: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"{resource} with id {resource_id} not found"
        )

class ValidationError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)

# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def hash_password(password: str) -> str:
    """Hash password using SHA256 (use bcrypt in production)"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return hash_password(password) == hashed

def generate_token() -> str:
    """Generate a simple token (use JWT in production)"""
    return str(uuid.uuid4())

def get_next_id(db: Dict[int, Dict]) -> int:
    """Get next available ID"""
    return max(db.keys()) + 1 if db else 1

# =============================================================================
# DEPENDENCIES
# =============================================================================

security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """Get current authenticated user"""
    token = credentials.credentials
    
    if token not in tokens_db:
        raise AuthenticationError("Invalid token")
    
    token_data = tokens_db[token]
    if token_data["expires_at"] < datetime.now():
        del tokens_db[token]
        raise AuthenticationError("Token expired")
    
    user_id = token_data["user_id"]
    user = users_db.get(user_id)
    
    if not user or not user["is_active"]:
        raise AuthenticationError("User not found or inactive")
    
    # Update last login
    user["last_login"] = datetime.now()
    
    return user

def require_role(required_role: UserRole):
    """Dependency factory for role-based access control"""
    def role_checker(current_user: Dict = Depends(get_current_user)) -> Dict:
        user_role = current_user["role"]
        
        # Admin can access everything
        if user_role == "admin":
            return current_user
        
        # Role hierarchy: admin > manager > developer > viewer
        role_hierarchy = {
            "admin": 4,
            "manager": 3,
            "developer": 2,
            "viewer": 1
        }
        
        if role_hierarchy.get(user_role, 0) < role_hierarchy.get(required_role, 0):
            raise PermissionDeniedError(f"Required role: {required_role}, your role: {user_role}")
        
        return current_user
    
    return role_checker

def get_project_or_404(project_id: int) -> Dict:
    """Get project by ID or raise 404"""
    project = projects_db.get(project_id)
    if not project:
        raise NotFoundError("Project", project_id)
    return project

def get_task_or_404(task_id: int) -> Dict:
    """Get task by ID or raise 404"""
    task = tasks_db.get(task_id)
    if not task:
        raise NotFoundError("Task", task_id)
    return task

def get_user_or_404(user_id: int) -> Dict:
    """Get user by ID or raise 404"""
    user = users_db.get(user_id)
    if not user:
        raise NotFoundError("User", user_id)
    return user

# =============================================================================
# AUTHENTICATION ENDPOINTS
# =============================================================================

@app.post("/auth/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED, tags=["Authentication"])
def register_user(user_data: UserCreate):
    """Register a new user"""
    # Check if username already exists
    for user in users_db.values():
        if user["username"] == user_data.username:
            raise ValidationError("Username already exists")
        if user["email"] == user_data.email:
            raise ValidationError("Email already exists")
    
    # Create new user
    user_id = get_next_id(users_db)
    new_user = {
        "id": user_id,
        "username": user_data.username,
        "email": user_data.email,
        "full_name": user_data.full_name,
        "role": user_data.role,
        "password_hash": hash_password(user_data.password),
        "created_at": datetime.now(),
        "last_login": None,
        "is_active": True
    }
    
    users_db[user_id] = new_user
    
    return UserResponse(**new_user)

@app.post("/auth/login", response_model=LoginResponse, tags=["Authentication"])
def login(login_data: LoginRequest):
    """Login user and return access token"""
    # Find user by username
    user = None
    for u in users_db.values():
        if u["username"] == login_data.username:
            user = u
            break
    
    if not user or not verify_password(login_data.password, user["password_hash"]):
        raise AuthenticationError("Invalid username or password")
    
    if not user["is_active"]:
        raise AuthenticationError("User account is disabled")
    
    # Generate token
    token = generate_token()
    tokens_db[token] = {
        "user_id": user["id"],
        "created_at": datetime.now(),
        "expires_at": datetime.now() + timedelta(hours=24)
    }
    
    return LoginResponse(
        access_token=token,
        user=UserResponse(**user)
    )

@app.post("/auth/logout", tags=["Authentication"])
def logout(current_user: Dict = Depends(get_current_user)):
    """Logout user and invalidate token"""
    # Remove all tokens for this user (in production, you'd remove just the current token)
    tokens_to_remove = []
    for token, token_data in tokens_db.items():
        if token_data["user_id"] == current_user["id"]:
            tokens_to_remove.append(token)
    
    for token in tokens_to_remove:
        del tokens_db[token]
    
    return {"message": "Successfully logged out"}

# =============================================================================
# USER MANAGEMENT ENDPOINTS
# =============================================================================

@app.get("/users/me", response_model=UserResponse, tags=["Users"])
def get_current_user_profile(current_user: Dict = Depends(get_current_user)):
    """Get current user's profile"""
    return UserResponse(**current_user)

@app.put("/users/me", response_model=UserResponse, tags=["Users"])
def update_current_user_profile(
    user_update: UserUpdate,
    current_user: Dict = Depends(get_current_user)
):
    """Update current user's profile"""
    user_id = current_user["id"]
    
    # Check email uniqueness if being updated
    if user_update.email:
        for uid, user in users_db.items():
            if uid != user_id and user["email"] == user_update.email:
                raise ValidationError("Email already exists")
    
    # Update user data
    update_data = user_update.dict(exclude_unset=True)
    users_db[user_id].update(update_data)
    
    return UserResponse(**users_db[user_id])

@app.get("/users", response_model=List[UserResponse], tags=["Users"])
def get_users(
    current_user: Dict = Depends(require_role(UserRole.manager)),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    role: Optional[UserRole] = Query(None),
    active_only: bool = Query(True)
):
    """Get list of users (manager+ required)"""
    users = list(users_db.values())
    
    # Apply filters
    if role:
        users = [u for u in users if u["role"] == role]
    if active_only:
        users = [u for u in users if u["is_active"]]
    
    # Apply pagination
    users = users[skip:skip + limit]
    
    return [UserResponse(**user) for user in users]

@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def get_user(
    user_id: int = Path(..., ge=1),
    current_user: Dict = Depends(require_role(UserRole.manager))
):
    """Get user by ID (manager+ required)"""
    user = get_user_or_404(user_id)
    return UserResponse(**user)

# =============================================================================
# PROJECT MANAGEMENT ENDPOINTS
# =============================================================================

@app.get("/projects", response_model=List[ProjectResponse], tags=["Projects"])
def get_projects(
    current_user: Dict = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[ProjectStatus] = Query(None)
):
    """Get list of projects"""
    projects = list(projects_db.values())
    
    # Apply filters
    if status:
        projects = [p for p in projects if p["status"] == status]
    
    # Apply pagination
    projects = projects[skip:skip + limit]
    
    # Add task counts
    result = []
    for project in projects:
        project_tasks = [t for t in tasks_db.values() if t["project_id"] == project["id"]]
        completed_tasks = [t for t in project_tasks if t["status"] == "done"]
        
        project_response = ProjectResponse(
            **project,
            task_count=len(project_tasks),
            completed_task_count=len(completed_tasks)
        )
        result.append(project_response)
    
    return result

@app.post("/projects", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED, tags=["Projects"])
def create_project(
    project_data: ProjectCreate,
    current_user: Dict = Depends(require_role(UserRole.manager))
):
    """Create a new project (manager+ required)"""
    project_id = get_next_id(projects_db)
    new_project = {
        "id": project_id,
        "created_at": datetime.now(),
        "created_by": current_user["id"],
        **project_data.dict()
    }
    
    projects_db[project_id] = new_project
    
    return ProjectResponse(**new_project, task_count=0, completed_task_count=0)

@app.get("/projects/{project_id}", response_model=ProjectResponse, tags=["Projects"])
def get_project(
    project_id: int = Path(..., ge=1),
    current_user: Dict = Depends(get_current_user)
):
    """Get project by ID"""
    project = get_project_or_404(project_id)
    
    # Add task counts
    project_tasks = [t for t in tasks_db.values() if t["project_id"] == project_id]
    completed_tasks = [t for t in project_tasks if t["status"] == "done"]
    
    return ProjectResponse(
        **project,
        task_count=len(project_tasks),
        completed_task_count=len(completed_tasks)
    )

@app.put("/projects/{project_id}", response_model=ProjectResponse, tags=["Projects"])
def update_project(
    project_id: int = Path(..., ge=1),
    project_update: ProjectUpdate = ...,
    current_user: Dict = Depends(require_role(UserRole.manager))
):
    """Update project (manager+ required)"""
    project = get_project_or_404(project_id)
    
    # Update project data
    update_data = project_update.dict(exclude_unset=True)
    projects_db[project_id].update(update_data)
    
    # Add task counts
    project_tasks = [t for t in tasks_db.values() if t["project_id"] == project_id]
    completed_tasks = [t for t in project_tasks if t["status"] == "done"]
    
    return ProjectResponse(
        **projects_db[project_id],
        task_count=len(project_tasks),
        completed_task_count=len(completed_tasks)
    )

# =============================================================================
# TASK MANAGEMENT ENDPOINTS
# =============================================================================

@app.get("/tasks", response_model=List[TaskResponse], tags=["Tasks"])
def get_tasks(
    current_user: Dict = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    project_id: Optional[int] = Query(None, ge=1),
    assigned_to: Optional[int] = Query(None, ge=1),
    status: Optional[TaskStatus] = Query(None),
    priority: Optional[TaskPriority] = Query(None)
):
    """Get list of tasks with filtering"""
    tasks = list(tasks_db.values())
    
    # Apply filters
    if project_id:
        tasks = [t for t in tasks if t["project_id"] == project_id]
    if assigned_to:
        tasks = [t for t in tasks if t["assigned_to"] == assigned_to]
    if status:
        tasks = [t for t in tasks if t["status"] == status]
    if priority:
        tasks = [t for t in tasks if t["priority"] == priority]
    
    # Apply pagination
    tasks = tasks[skip:skip + limit]
    
    return [TaskResponse(**task) for task in tasks]

@app.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED, tags=["Tasks"])
def create_task(
    task_data: TaskCreate,
    current_user: Dict = Depends(get_current_user)
):
    """Create a new task"""
    # Validate project exists if specified
    if task_data.project_id:
        get_project_or_404(task_data.project_id)
    
    # Validate assigned user exists if specified
    if task_data.assigned_to:
        get_user_or_404(task_data.assigned_to)
    
    task_id = get_next_id(tasks_db)
    new_task = {
        "id": task_id,
        "created_at": datetime.now(),
        "created_by": current_user["id"],
        "updated_at": None,
        "completed_at": None,
        **task_data.dict()
    }
    
    tasks_db[task_id] = new_task
    
    return TaskResponse(**new_task)

@app.get("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
def get_task(
    task_id: int = Path(..., ge=1),
    current_user: Dict = Depends(get_current_user)
):
    """Get task by ID"""
    task = get_task_or_404(task_id)
    return TaskResponse(**task)

@app.put("/tasks/{task_id}", response_model=TaskResponse, tags=["Tasks"])
def update_task(
    task_id: int = Path(..., ge=1),
    task_update: TaskUpdate = ...,
    current_user: Dict = Depends(get_current_user)
):
    """Update task"""
    task = get_task_or_404(task_id)
    
    # Check permissions: only creator, assignee, or manager+ can update
    can_update = (
        task["created_by"] == current_user["id"] or
        task["assigned_to"] == current_user["id"] or
        current_user["role"] in ["manager", "admin"]
    )
    
    if not can_update:
        raise PermissionDeniedError("You can only update tasks you created or are assigned to")
    
    # Validate assigned user exists if being updated
    if task_update.assigned_to:
        get_user_or_404(task_update.assigned_to)
    
    # Update task data
    update_data = task_update.dict(exclude_unset=True)
    tasks_db[task_id].update(update_data)
    tasks_db[task_id]["updated_at"] = datetime.now()
    
    # Set completed_at if status changed to done
    if task_update.status == TaskStatus.done and task["status"] != TaskStatus.done:
        tasks_db[task_id]["completed_at"] = datetime.now()
    elif task_update.status and task_update.status != TaskStatus.done:
        tasks_db[task_id]["completed_at"] = None
    
    return TaskResponse(**tasks_db[task_id])

@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Tasks"])
def delete_task(
    task_id: int = Path(..., ge=1),
    current_user: Dict = Depends(get_current_user)
):
    """Delete task"""
    task = get_task_or_404(task_id)
    
    # Check permissions: only creator or manager+ can delete
    can_delete = (
        task["created_by"] == current_user["id"] or
        current_user["role"] in ["manager", "admin"]
    )
    
    if not can_delete:
        raise PermissionDeniedError("You can only delete tasks you created")
    
    del tasks_db[task_id]

# =============================================================================
# STATISTICS AND REPORTING
# =============================================================================

@app.get("/stats/dashboard", tags=["Statistics"])
def get_dashboard_stats(current_user: Dict = Depends(get_current_user)):
    """Get dashboard statistics"""
    # Calculate various statistics
    total_projects = len(projects_db)
    active_projects = len([p for p in projects_db.values() if p["status"] == "active"])
    
    total_tasks = len(tasks_db)
    my_tasks = len([t for t in tasks_db.values() if t["assigned_to"] == current_user["id"]])
    completed_tasks = len([t for t in tasks_db.values() if t["status"] == "done"])
    
    # Task status breakdown
    status_breakdown = {}
    for status in TaskStatus:
        status_breakdown[status.value] = len([t for t in tasks_db.values() if t["status"] == status])
    
    # Priority breakdown
    priority_breakdown = {}
    for priority in TaskPriority:
        priority_breakdown[priority.value] = len([t for t in tasks_db.values() if t["priority"] == priority])
    
    return {
        "user": UserResponse(**current_user),
        "projects": {
            "total": total_projects,
            "active": active_projects,
        },
        "tasks": {
            "total": total_tasks,
            "my_tasks": my_tasks,
            "completed": completed_tasks,
            "completion_rate": round(completed_tasks / total_tasks * 100, 1) if total_tasks > 0 else 0,
            "status_breakdown": status_breakdown,
            "priority_breakdown": priority_breakdown
        }
    }

# =============================================================================
# HEALTH CHECK
# =============================================================================

@app.get("/health", tags=["System"])
def health_check():
    """API health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "database": {
            "users": len(users_db),
            "projects": len(projects_db),
            "tasks": len(tasks_db),
            "active_tokens": len(tokens_db)
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Complete Project Example Features:

1. **Authentication System**:
   - User registration and login
   - Token-based authentication
   - Role-based access control
   - Password hashing and validation

2. **User Management**:
   - User profiles and updates
   - Role hierarchy (admin > manager > developer > viewer)
   - User listing with filtering

3. **Project Management**:
   - CRUD operations for projects
   - Project status tracking
   - Task counting and statistics

4. **Task Management**:
   - Comprehensive task CRUD
   - Task assignment and status tracking
   - Priority and due date management
   - Permission-based access control

5. **Data Validation**:
   - Pydantic models with validators
   - Custom validation rules
   - Email and password validation

6. **Error Handling**:
   - Custom exception classes
   - Proper HTTP status codes
   - Detailed error messages

7. **Dependencies**:
   - Authentication dependencies
   - Role-based access control
   - Resource validation

8. **API Features**:
   - Pagination and filtering
   - Statistics and reporting
   - Health checks
   - CORS support

To test this API:

1. Register a user:
POST /auth/register
{
  "username": "testuser",
  "email": "test@example.com",
  "full_name": "Test User",
  "role": "developer",
  "password": "TestPass123!"
}

2. Login:
POST /auth/login
{
  "username": "testuser",
  "password": "TestPass123!"
}

3. Use the token in Authorization header:
Authorization: Bearer <your-token>

4. Create projects and tasks, explore the API!

Visit http://127.0.0.1:8000/docs for interactive documentation.

This example demonstrates production-ready patterns:
- Authentication and authorization
- Data validation and error handling
- Proper HTTP status codes
- Clean code organization
- Comprehensive API documentation
"""