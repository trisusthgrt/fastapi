"""
FastAPI - Your First API
========================

This file demonstrates the basics of creating a FastAPI application
with different types of endpoints.

Run this file with: uvicorn 02_first_api:app --reload
"""

from fastapi import FastAPI
from typing import Optional

# Create FastAPI instance
app = FastAPI(
    title="My First FastAPI App",
    description="A simple API to demonstrate FastAPI basics",
    version="1.0.0",
)

# Basic GET endpoint
@app.get("/")
def read_root():
    """
    Root endpoint - returns a welcome message
    """
    return {"message": "Welcome to FastAPI!", "status": "success"}

# GET endpoint with path parameter
@app.get("/items/{item_id}")
def read_item(item_id: int):
    """
    Get an item by ID
    
    - **item_id**: The ID of the item to retrieve (must be an integer)
    """
    return {"item_id": item_id, "name": f"Item {item_id}"}

# GET endpoint with query parameters
@app.get("/items/{item_id}/details")
def read_item_details(item_id: int, q: Optional[str] = None, limit: int = 10):
    """
    Get item details with optional query parameters
    
    - **item_id**: The ID of the item
    - **q**: Optional search query
    - **limit**: Number of results to return (default: 10)
    """
    result = {"item_id": item_id, "limit": limit}
    if q:
        result["query"] = q
    return result

# Multiple HTTP methods
@app.get("/users/{user_id}")
def get_user(user_id: int):
    """Get user information"""
    return {"user_id": user_id, "name": f"User {user_id}", "active": True}

@app.post("/users")
def create_user():
    """Create a new user"""
    return {"message": "User created successfully", "user_id": 123}

@app.put("/users/{user_id}")
def update_user(user_id: int):
    """Update an existing user"""
    return {"message": f"User {user_id} updated successfully"}

@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    """Delete a user"""
    return {"message": f"User {user_id} deleted successfully"}

# Endpoint with multiple path parameters
@app.get("/users/{user_id}/posts/{post_id}")
def get_user_post(user_id: int, post_id: int):
    """
    Get a specific post by a specific user
    """
    return {
        "user_id": user_id,
        "post_id": post_id,
        "title": f"Post {post_id} by User {user_id}",
        "content": "This is the post content..."
    }

# Endpoint with boolean parameter
@app.get("/products")
def get_products(active: bool = True, featured: bool = False):
    """
    Get products with filters
    
    - **active**: Show only active products (default: True)
    - **featured**: Show only featured products (default: False)
    """
    return {
        "filters": {"active": active, "featured": featured},
        "products": [
            {"id": 1, "name": "Product 1", "active": active, "featured": featured},
            {"id": 2, "name": "Product 2", "active": active, "featured": featured},
        ]
    }

# Endpoint returning different data types
@app.get("/stats")
def get_stats():
    """
    Get application statistics
    """
    return {
        "total_users": 1250,
        "active_sessions": 45,
        "server_uptime": "7 days, 3 hours",
        "database_size": "2.3 GB",
        "last_backup": "2024-01-15T10:30:00Z",
        "features_enabled": ["analytics", "notifications", "real_time_sync"],
        "health_check": {
            "database": "healthy",
            "cache": "healthy",
            "external_apis": "healthy"
        }
    }

# If you run this file directly
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Testing Your API:

1. Start the server:
   uvicorn 02_first_api:app --reload

2. Visit these URLs:
   - http://127.0.0.1:8000/ (root endpoint)
   - http://127.0.0.1:8000/items/42 (path parameter)
   - http://127.0.0.1:8000/items/42/details?q=search&limit=5 (query parameters)
   - http://127.0.0.1:8000/users/1 (GET user)
   - http://127.0.0.1:8000/products?active=true&featured=false (boolean parameters)

3. Interactive Documentation:
   - http://127.0.0.1:8000/docs (Swagger UI)
   - http://127.0.0.1:8000/redoc (ReDoc)

4. Test POST, PUT, DELETE endpoints using the interactive docs
   or tools like curl, Postman, or httpie

Key Concepts Demonstrated:
- Creating a FastAPI app instance
- Different HTTP methods (GET, POST, PUT, DELETE)
- Path parameters with type hints
- Query parameters with defaults
- Optional parameters
- Multiple parameters
- Automatic type conversion
- API documentation with docstrings
"""