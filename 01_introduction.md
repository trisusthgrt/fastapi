# FastAPI Introduction & Setup

## What is FastAPI?

FastAPI is a modern Python web framework designed for building APIs quickly and efficiently. Created by Sebastian Ramirez, it leverages Python type hints to provide automatic data validation, serialization, and documentation.

## Why FastAPI?

### Performance
- One of the fastest Python frameworks available
- Built on Starlette for web parts and Pydantic for data parts
- Async support out of the box

### Developer Experience
- Automatic interactive API documentation (Swagger UI)
- Type hints provide IDE autocompletion and error detection
- Minimal boilerplate code

### Standards-Based
- Fully compatible with OpenAPI (Swagger)
- JSON Schema for data validation
- OAuth2 with JWT tokens support

## Installation

### Requirements
- Python 3.7+
- pip (Python package manager)

### Install FastAPI
```bash
# Install FastAPI
pip install fastapi

# Install ASGI server (Uvicorn)
pip install "uvicorn[standard]"

# Optional: Install all dependencies
pip install "fastapi[all]"
```

### Additional Packages (Optional)
```bash
# For database support
pip install sqlalchemy databases[postgresql]

# For authentication
pip install python-jose[cryptography] passlib[bcrypt]

# For file uploads
pip install python-multipart

# For email validation
pip install email-validator

# For testing
pip install pytest httpx
```

## Development Environment Setup

### 1. Create a Project Directory
```bash
mkdir fastapi-tutorial
cd fastapi-tutorial
```

### 2. Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv env
env\Scripts\activate

# macOS/Linux
python3 -m venv env
source env/bin/activate
```

### 3. Install Dependencies
```bash
pip install fastapi uvicorn
```

### 4. Create Your First File
Create `main.py`:
```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello FastAPI!"}
```

### 5. Run the Application
```bash
uvicorn main:app --reload
```

The `--reload` flag enables auto-reload during development.

## Understanding the Basics

### ASGI (Asynchronous Server Gateway Interface)
- FastAPI is built on ASGI
- Supports both async and regular Python functions
- Allows handling of WebSockets, background tasks, and more

### Type Hints
FastAPI heavily uses Python type hints for:
- Data validation
- Automatic documentation
- IDE support
- Error prevention

### Pydantic Models
- Used for data validation and serialization
- Automatic JSON Schema generation
- Rich error messages

## Available Endpoints After Setup

Once your server is running, you can access:

1. **Your API**: http://127.0.0.1:8000
2. **Interactive Documentation**: http://127.0.0.1:8000/docs
3. **Alternative Documentation**: http://127.0.0.1:8000/redoc
4. **OpenAPI Schema**: http://127.0.0.1:8000/openapi.json

## Next Steps

Now that you have FastAPI installed and running, let's dive into creating your first API with different types of endpoints and parameters!