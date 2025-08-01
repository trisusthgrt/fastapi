# FastAPI Complete Tutorial - Getting Started

Welcome to the most comprehensive FastAPI tutorial! This guide will take you from beginner to advanced FastAPI developer.

## 🚀 Quick Start

### 1. Installation

```bash
# Create a virtual environment (recommended)
python -m venv fastapi-env

# Activate virtual environment
# Windows:
fastapi-env\Scripts\activate
# macOS/Linux:
source fastapi-env/bin/activate

# Install FastAPI and dependencies
pip install fastapi uvicorn[standard]

# Optional: Install all additional packages for complete examples
pip install sqlalchemy databases[postgresql] python-jose[cryptography] passlib[bcrypt] python-multipart email-validator pytest httpx
```

### 2. Run Your First Example

```bash
# Start with the basic example
uvicorn 02_first_api:app --reload

# Visit the interactive docs at:
# http://127.0.0.1:8000/docs
```

## 📚 Learning Path

### Phase 1: Fundamentals (Essential)

1. **[Introduction & Setup](01_introduction.md)**
   - What is FastAPI and why use it
   - Installation and environment setup
   - Understanding ASGI and async concepts

2. **[Your First API](02_first_api.py)**
   ```bash
   uvicorn 02_first_api:app --reload
   ```
   - Basic endpoints and HTTP methods
   - Path and query parameters
   - Automatic documentation

3. **[Basic Concepts](03_basic_concepts.py)**
   ```bash
   uvicorn 03_basic_concepts:app --reload
   ```
   - App configuration and metadata
   - Route organization with tags
   - Error handling basics

### Phase 2: Core Features (Important)

4. **[Path Parameters](04_path_parameters.py)**
   ```bash
   uvicorn 04_path_parameters:app --reload
   ```
   - Type conversion and validation
   - Enums and constraints
   - Path converters

5. **[Query Parameters](05_query_parameters.py)**
   ```bash
   uvicorn 05_query_parameters:app --reload
   ```
   - Optional parameters and defaults
   - List parameters
   - Advanced validation

6. **[Request Body & Models](06_request_body.py)**
   ```bash
   uvicorn 06_request_body:app --reload
   ```
   - Pydantic models
   - Field validation
   - Nested models and inheritance

7. **[Response Models](07_response_models.py)**
   ```bash
   uvicorn 07_response_models:app --reload
   ```
   - Response validation
   - Multiple response models
   - Data filtering and serialization

8. **[Status Codes & Headers](08_status_codes.py)**
   ```bash
   uvicorn 08_status_codes:app --reload
   ```
   - HTTP status codes
   - Custom headers
   - Response classes

### Phase 3: Advanced Validation & Error Handling

9. **[Data Validation](09_validation.py)**
   ```bash
   uvicorn 09_validation:app --reload
   ```
   - Custom validators
   - Cross-field validation
   - Complex validation scenarios

10. **[Error Handling](10_error_handling.py)**
    ```bash
    uvicorn 10_error_handling:app --reload
    ```
    - Custom exceptions
    - Global error handlers
    - Structured error responses

11. **[Dependencies](11_dependencies.py)**
    ```bash
    uvicorn 11_dependencies:app --reload
    ```
    - Dependency injection
    - Security dependencies
    - Class-based dependencies

### Phase 4: Production Features (Coming Soon)

12. **Authentication & Security**
    - JWT tokens
    - OAuth2 with scopes
    - Password hashing

13. **Database Integration**
    - SQLAlchemy setup
    - CRUD operations
    - Database relationships

14. **File Operations**
    - File uploads
    - Static files
    - Image processing

15. **Background Tasks**
    - Celery integration
    - Task queues
    - Async operations

16. **WebSockets**
    - Real-time communication
    - Chat applications
    - Live updates

17. **Testing**
    - Unit testing
    - Integration testing
    - Test dependencies

18. **Deployment**
    - Docker containerization
    - Production configuration
    - Performance optimization

## 🧪 Testing the Examples

### Interactive Documentation

Every example includes automatic interactive documentation:

```bash
# Start any example
uvicorn 03_basic_concepts:app --reload

# Then visit:
# - Swagger UI: http://127.0.0.1:8000/docs
# - ReDoc: http://127.0.0.1:8000/redoc
# - OpenAPI JSON: http://127.0.0.1:8000/openapi.json
```

### Command Line Testing

```bash
# Using curl
curl -X GET "http://127.0.0.1:8000/items/1"

# Using httpie (install with: pip install httpie)
http GET http://127.0.0.1:8000/items/1

# POST request with JSON
curl -X POST "http://127.0.0.1:8000/items/" \
  -H "Content-Type: application/json" \
  -d '{"name": "Laptop", "price": 999.99}'
```

### Python Testing

```python
import requests

# Test GET endpoint
response = requests.get("http://127.0.0.1:8000/items/1")
print(response.json())

# Test POST endpoint
response = requests.post(
    "http://127.0.0.1:8000/items/",
    json={"name": "Laptop", "price": 999.99}
)
print(response.json())
```

## 🎯 Key Concepts to Master

### 1. **Type Hints & Pydantic**
- FastAPI uses Python type hints for everything
- Pydantic models for data validation
- Automatic JSON Schema generation

### 2. **Async/Await**
```python
# Synchronous (blocking)
@app.get("/sync")
def sync_endpoint():
    return {"message": "Hello"}

# Asynchronous (non-blocking)
@app.get("/async")
async def async_endpoint():
    await some_async_operation()
    return {"message": "Hello"}
```

### 3. **Dependency Injection**
```python
def common_params(skip: int = 0, limit: int = 10):
    return {"skip": skip, "limit": limit}

@app.get("/items/")
def read_items(commons: dict = Depends(common_params)):
    return commons
```

### 4. **Request/Response Models**
```python
class ItemCreate(BaseModel):
    name: str
    price: float

class ItemResponse(BaseModel):
    id: int
    name: str
    price: float

@app.post("/items/", response_model=ItemResponse)
def create_item(item: ItemCreate):
    return ItemResponse(id=1, **item.dict())
```

## 🔧 Development Tips

### 1. **Hot Reload**
Always use `--reload` during development:
```bash
uvicorn main:app --reload
```

### 2. **Environment Variables**
```python
from pydantic import BaseSettings

class Settings(BaseSettings):
    app_name: str = "FastAPI App"
    debug: bool = False
    
    class Config:
        env_file = ".env"
```

### 3. **API Versioning**
```python
app = FastAPI()

v1_router = APIRouter(prefix="/api/v1")
v2_router = APIRouter(prefix="/api/v2")

app.include_router(v1_router)
app.include_router(v2_router)
```

### 4. **CORS for Frontend Integration**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 🎁 Bonus Examples

### Simple Todo API
```python
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List

app = FastAPI()

todos = []

class Todo(BaseModel):
    id: int
    title: str
    completed: bool = False

@app.post("/todos/", response_model=Todo)
def create_todo(todo: Todo):
    todos.append(todo)
    return todo

@app.get("/todos/", response_model=List[Todo])
def get_todos():
    return todos
```

### Health Check Endpoint
```python
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    }
```

## 🐛 Common Issues & Solutions

### 1. **Import Errors**
```bash
# Make sure you're in the correct directory
cd /path/to/your/fastapi/project

# And the virtual environment is activated
source fastapi-env/bin/activate  # or fastapi-env\Scripts\activate on Windows
```

### 2. **Port Already in Use**
```bash
# Use a different port
uvicorn main:app --reload --port 8001

# Or kill the process using port 8000
# Windows: taskkill /PID <pid> /F
# macOS/Linux: kill -9 <pid>
```

### 3. **Validation Errors**
- Check your Pydantic models match the request data
- Use the interactive docs to see expected schema
- Pay attention to required vs optional fields

### 4. **CORS Issues**
```python
# Add CORS middleware for frontend development
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## 📖 Next Steps

1. **Practice**: Run through all the examples in order
2. **Experiment**: Modify the examples to see how they work
3. **Build**: Create your own API project
4. **Learn**: Explore the official FastAPI documentation
5. **Community**: Join the FastAPI community and contribute

## 🔗 Useful Resources

- [FastAPI Official Documentation](https://fastapi.tiangolo.com/)
- [Pydantic Documentation](https://pydantic-docs.helpmanual.io/)
- [Python Type Hints](https://docs.python.org/3/library/typing.html)
- [HTTP Status Codes](https://httpstatuses.com/)
- [OpenAPI Specification](https://swagger.io/specification/)

## 🎉 You're Ready!

Start with `02_first_api.py` and work your way through each example. Don't hesitate to experiment and modify the code to better understand how everything works.

Happy coding with FastAPI! 🚀