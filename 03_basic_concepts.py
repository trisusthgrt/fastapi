"""
FastAPI - Basic Concepts
========================

This file demonstrates fundamental FastAPI concepts including:
- App configuration
- Route organization
- Tags and metadata
- Response customization
- Basic error handling

Run with: uvicorn 03_basic_concepts:app --reload
"""

from fastapi import FastAPI, HTTPException, status
from typing import Optional, List
import datetime

# Create FastAPI app with detailed configuration
app = FastAPI(
    title="FastAPI Basic Concepts",
    description="""
    A comprehensive example demonstrating FastAPI basic concepts.
    
    This API includes:
    * **Items**: Manage items with CRUD operations
    * **Users**: User management
    * **Health**: System health checks
    """,
    version="1.0.0",
    terms_of_service="http://example.com/terms/",
    contact={
        "name": "API Support",
        "url": "http://www.example.com/contact/",
        "email": "support@example.com",
    },
    license_info={
        "name": "Apache 2.0",
        "url": "https://www.apache.org/licenses/LICENSE-2.0.html",
    },
)

# Sample data for demonstration
items_db = {
    1: {"id": 1, "name": "Laptop", "price": 999.99, "description": "High-performance laptop"},
    2: {"id": 2, "name": "Mouse", "price": 29.99, "description": "Wireless mouse"},
    3: {"id": 3, "name": "Keyboard", "price": 79.99, "description": "Mechanical keyboard"},
}

users_db = {
    1: {"id": 1, "username": "john_doe", "email": "john@example.com", "active": True},
    2: {"id": 2, "username": "jane_smith", "email": "jane@example.com", "active": True},
}

# =============================================================================
# BASIC ROUTES WITH TAGS AND METADATA
# =============================================================================

@app.get("/", tags=["root"])
def read_root():
    """
    Root endpoint providing API information
    """
    return {
        "message": "Welcome to FastAPI Basic Concepts",
        "version": "1.0.0",
        "timestamp": datetime.datetime.now().isoformat(),
        "docs_url": "/docs",
        "redoc_url": "/redoc"
    }

# =============================================================================
# ITEMS ENDPOINTS (with tags for organization)
# =============================================================================

@app.get("/items", tags=["items"], summary="Get all items")
def get_items(skip: int = 0, limit: int = 10, search: Optional[str] = None):
    """
    Retrieve items with pagination and optional search
    
    - **skip**: Number of items to skip (for pagination)
    - **limit**: Maximum number of items to return
    - **search**: Optional search term to filter items
    """
    items = list(items_db.values())
    
    # Apply search filter if provided
    if search:
        items = [item for item in items if search.lower() in item["name"].lower()]
    
    # Apply pagination
    items = items[skip:skip + limit]
    
    return {
        "items": items,
        "total": len(items_db),
        "skip": skip,
        "limit": limit,
        "search": search
    }

@app.get("/items/{item_id}", tags=["items"], summary="Get item by ID")
def get_item(item_id: int):
    """
    Get a specific item by its ID
    
    - **item_id**: The ID of the item to retrieve
    
    Returns the item if found, otherwise raises 404 error
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    return items_db[item_id]

@app.post("/items", tags=["items"], status_code=status.HTTP_201_CREATED)
def create_item(name: str, price: float, description: Optional[str] = None):
    """
    Create a new item
    
    - **name**: Name of the item
    - **price**: Price of the item
    - **description**: Optional description of the item
    """
    # Generate new ID
    new_id = max(items_db.keys()) + 1 if items_db else 1
    
    new_item = {
        "id": new_id,
        "name": name,
        "price": price,
        "description": description or f"Description for {name}"
    }
    
    items_db[new_id] = new_item
    return new_item

@app.put("/items/{item_id}", tags=["items"])
def update_item(item_id: int, name: Optional[str] = None, 
                price: Optional[float] = None, description: Optional[str] = None):
    """
    Update an existing item
    
    - **item_id**: ID of the item to update
    - **name**: New name (optional)
    - **price**: New price (optional)
    - **description**: New description (optional)
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    item = items_db[item_id]
    
    # Update only provided fields
    if name is not None:
        item["name"] = name
    if price is not None:
        item["price"] = price
    if description is not None:
        item["description"] = description
    
    return item

@app.delete("/items/{item_id}", tags=["items"])
def delete_item(item_id: int):
    """
    Delete an item by ID
    
    - **item_id**: ID of the item to delete
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    deleted_item = items_db.pop(item_id)
    return {"message": f"Item {item_id} deleted successfully", "deleted_item": deleted_item}

# =============================================================================
# USERS ENDPOINTS
# =============================================================================

@app.get("/users", tags=["users"])
def get_users(active_only: bool = True):
    """
    Get all users, optionally filtered by active status
    
    - **active_only**: If true, return only active users
    """
    users = list(users_db.values())
    
    if active_only:
        users = [user for user in users if user["active"]]
    
    return {"users": users, "count": len(users)}

@app.get("/users/{user_id}", tags=["users"])
def get_user(user_id: int):
    """
    Get a specific user by ID
    """
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    
    return users_db[user_id]

@app.patch("/users/{user_id}/status", tags=["users"])
def toggle_user_status(user_id: int):
    """
    Toggle user active status
    """
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    
    user = users_db[user_id]
    user["active"] = not user["active"]
    
    return {
        "message": f"User {user_id} status updated",
        "user": user
    }

# =============================================================================
# HEALTH AND STATUS ENDPOINTS
# =============================================================================

@app.get("/health", tags=["system"], summary="Health check")
def health_check():
    """
    Simple health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.datetime.now().isoformat(),
        "uptime": "5 minutes",  # In real app, calculate actual uptime
        "version": "1.0.0"
    }

@app.get("/status", tags=["system"])
def get_status():
    """
    Detailed system status
    """
    return {
        "application": {
            "name": "FastAPI Basic Concepts",
            "version": "1.0.0",
            "environment": "development"
        },
        "database": {
            "items_count": len(items_db),
            "users_count": len(users_db),
            "total_records": len(items_db) + len(users_db)
        },
        "system": {
            "timestamp": datetime.datetime.now().isoformat(),
            "python_version": "3.8+",
            "fastapi_version": "0.68+"
        }
    }

# =============================================================================
# SEARCH ENDPOINTS (Demonstrating query parameters)
# =============================================================================

@app.get("/search", tags=["search"])
def search_all(
    q: str,
    item_search: bool = True,
    user_search: bool = True,
    limit: int = 10
):
    """
    Search across items and users
    
    - **q**: Search query
    - **item_search**: Include items in search
    - **user_search**: Include users in search
    - **limit**: Maximum results to return
    """
    results = {"query": q, "results": []}
    
    if item_search:
        matching_items = [
            {"type": "item", "data": item}
            for item in items_db.values()
            if q.lower() in item["name"].lower() or q.lower() in item["description"].lower()
        ]
        results["results"].extend(matching_items)
    
    if user_search:
        matching_users = [
            {"type": "user", "data": user}
            for user in users_db.values()
            if q.lower() in user["username"].lower() or q.lower() in user["email"].lower()
        ]
        results["results"].extend(matching_users)
    
    # Apply limit
    results["results"] = results["results"][:limit]
    results["count"] = len(results["results"])
    
    return results

# =============================================================================
# ERROR DEMONSTRATION
# =============================================================================

@app.get("/error-demo/{error_type}", tags=["demo"])
def error_demo(error_type: str):
    """
    Demonstrate different types of errors
    
    - **error_type**: Type of error to demonstrate (404, 400, 500)
    """
    if error_type == "404":
        raise HTTPException(status_code=404, detail="Resource not found")
    elif error_type == "400":
        raise HTTPException(status_code=400, detail="Bad request example")
    elif error_type == "500":
        raise HTTPException(status_code=500, detail="Internal server error example")
    else:
        return {"message": f"No error for type: {error_type}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Key Concepts Demonstrated:

1. **App Configuration**: Title, description, metadata
2. **Tags**: Organizing endpoints into groups
3. **Status Codes**: Using status module for HTTP status codes
4. **Error Handling**: HTTPException for proper error responses
5. **Query Parameters**: Optional and required parameters
6. **Path Parameters**: With type hints and validation
7. **Documentation**: Docstrings for automatic API docs
8. **CRUD Operations**: Create, Read, Update, Delete
9. **Response Customization**: Different response formats
10. **Route Organization**: Logical grouping of related endpoints

Try the following endpoints:
- GET /docs - Interactive documentation
- GET /items - List items with pagination
- POST /items - Create new item
- GET /search?q=laptop - Search functionality
- GET /health - Health check
- GET /error-demo/404 - Error handling demo
"""