"""
FastAPI - Dependencies
=====================

This file demonstrates comprehensive dependency injection in FastAPI:
- Basic dependencies
- Dependencies with parameters
- Sub-dependencies
- Global dependencies
- Class-based dependencies
- Dependencies in path operations
- Security dependencies
- Database dependencies

Run with: uvicorn 11_dependencies:app --reload
"""

from fastapi import FastAPI, Depends, HTTPException, Query, Header, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List, Dict, Any, Annotated
from datetime import datetime, timedelta
import time
import uuid

app = FastAPI(title="Dependencies Demo", version="1.0.0")

# Sample data
users_db = {
    1: {"id": 1, "username": "john", "email": "john@example.com", "role": "user", "active": True},
    2: {"id": 2, "username": "admin", "email": "admin@example.com", "role": "admin", "active": True},
    3: {"id": 3, "username": "jane", "email": "jane@example.com", "role": "user", "active": False},
}

items_db = {
    1: {"id": 1, "name": "Laptop", "price": 999.99, "owner_id": 1},
    2: {"id": 2, "name": "Mouse", "price": 29.99, "owner_id": 1},
    3: {"id": 3, "name": "Keyboard", "price": 79.99, "owner_id": 2},
}

# Mock authentication tokens
valid_tokens = {
    "user_token_123": {"user_id": 1, "expires": datetime.now() + timedelta(hours=1)},
    "admin_token_456": {"user_id": 2, "expires": datetime.now() + timedelta(hours=1)},
}

# =============================================================================
# BASIC DEPENDENCIES
# =============================================================================

def get_current_timestamp():
    """Basic dependency that returns current timestamp"""
    return datetime.now()

def get_request_id():
    """Dependency that generates a unique request ID"""
    return str(uuid.uuid4())

def common_parameters(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Number of items to return")
):
    """Common pagination parameters dependency"""
    return {"skip": skip, "limit": limit}

@app.get("/basic/items", tags=["basic-dependencies"])
def get_items_basic(
    commons: dict = Depends(common_parameters),
    timestamp: datetime = Depends(get_current_timestamp),
    request_id: str = Depends(get_request_id)
):
    """
    Get items using basic dependencies
    """
    all_items = list(items_db.values())
    items = all_items[commons["skip"]:commons["skip"] + commons["limit"]]
    
    return {
        "items": items,
        "pagination": commons,
        "timestamp": timestamp,
        "request_id": request_id,
        "total": len(all_items)
    }

# =============================================================================
# DEPENDENCIES WITH PARAMETERS
# =============================================================================

def get_user_by_id(user_id: int):
    """Dependency that gets user by ID"""
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    return users_db[user_id]

def get_active_user_by_id(user_id: int):
    """Dependency that gets active user by ID"""
    user = get_user_by_id(user_id)
    if not user["active"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not active"
        )
    return user

def validate_user_role(required_role: str):
    """Factory function that returns a dependency to validate user role"""
    def role_validator(user: dict = Depends(get_active_user_by_id)):
        if user["role"] != required_role and user["role"] != "admin":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required role: {required_role}, user role: {user['role']}"
            )
        return user
    return role_validator

@app.get("/users/{user_id}/profile", tags=["parameterized-dependencies"])
def get_user_profile(user: dict = Depends(get_active_user_by_id)):
    """
    Get user profile - requires active user
    """
    return {"profile": user, "message": "Profile retrieved successfully"}

@app.get("/admin/users", tags=["parameterized-dependencies"])
def get_all_users_admin(admin_user: dict = Depends(validate_user_role("admin"))):
    """
    Admin endpoint to get all users - requires admin role
    """
    return {
        "users": list(users_db.values()),
        "accessed_by": admin_user["username"],
        "admin_access": True
    }

# =============================================================================
# SUB-DEPENDENCIES
# =============================================================================

def get_db_connection():
    """Simulate database connection"""
    print("Opening database connection...")
    return {"connection": "db_connection_mock", "connected_at": datetime.now()}

def get_user_repository(db: dict = Depends(get_db_connection)):
    """User repository dependency that depends on database connection"""
    class UserRepository:
        def __init__(self, db_connection):
            self.db = db_connection
        
        def get_user(self, user_id: int):
            return users_db.get(user_id)
        
        def get_all_users(self):
            return list(users_db.values())
        
        def create_user(self, user_data: dict):
            new_id = max(users_db.keys()) + 1 if users_db else 1
            user_data["id"] = new_id
            users_db[new_id] = user_data
            return user_data
    
    return UserRepository(db)

def get_item_repository(db: dict = Depends(get_db_connection)):
    """Item repository dependency"""
    class ItemRepository:
        def __init__(self, db_connection):
            self.db = db_connection
        
        def get_item(self, item_id: int):
            return items_db.get(item_id)
        
        def get_items_by_user(self, user_id: int):
            return [item for item in items_db.values() if item["owner_id"] == user_id]
        
        def create_item(self, item_data: dict):
            new_id = max(items_db.keys()) + 1 if items_db else 1
            item_data["id"] = new_id
            items_db[new_id] = item_data
            return item_data
    
    return ItemRepository(db)

@app.get("/repository/users/{user_id}/items", tags=["sub-dependencies"])
def get_user_items(
    user_id: int,
    user_repo: Any = Depends(get_user_repository),
    item_repo: Any = Depends(get_item_repository)
):
    """
    Get user's items using repository pattern with sub-dependencies
    """
    user = user_repo.get_user(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    items = item_repo.get_items_by_user(user_id)
    
    return {
        "user": user,
        "items": items,
        "total_items": len(items)
    }

# =============================================================================
# CLASS-BASED DEPENDENCIES
# =============================================================================

class AuthenticationService:
    """Authentication service as a class dependency"""
    
    def __init__(self):
        self.security = HTTPBearer()
    
    def __call__(self, credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer())):
        token = credentials.credentials
        
        if token not in valid_tokens:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token"
            )
        
        token_data = valid_tokens[token]
        if token_data["expires"] < datetime.now():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token has expired"
            )
        
        user_id = token_data["user_id"]
        user = users_db.get(user_id)
        if not user or not user["active"]:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        return user

class RateLimiter:
    """Rate limiting dependency"""
    
    def __init__(self, max_requests: int = 10, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = {}  # In real app, use Redis or similar
    
    def __call__(self, request_id: str = Depends(get_request_id)):
        now = time.time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        self.requests = {
            req_id: timestamp for req_id, timestamp in self.requests.items()
            if timestamp > window_start
        }
        
        # Check current request count
        current_requests = len(self.requests)
        if current_requests >= self.max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Max {self.max_requests} requests per {self.window_seconds} seconds"
            )
        
        # Record this request
        self.requests[request_id] = now
        
        return {
            "requests_used": current_requests + 1,
            "requests_remaining": self.max_requests - current_requests - 1,
            "window_seconds": self.window_seconds
        }

class PermissionChecker:
    """Permission checking dependency"""
    
    def __init__(self, required_permission: str):
        self.required_permission = required_permission
    
    def __call__(self, user: dict = Depends(AuthenticationService())):
        # Simple permission check (in real app, check user permissions from database)
        user_permissions = {
            "admin": ["read", "write", "delete", "admin"],
            "user": ["read", "write"]
        }.get(user["role"], [])
        
        if self.required_permission not in user_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Permission '{self.required_permission}' required"
            )
        
        return user

# Create instances
auth_service = AuthenticationService()
rate_limiter = RateLimiter(max_requests=5, window_seconds=60)

@app.get("/secure/profile", tags=["class-dependencies"])
def get_secure_profile(
    user: dict = Depends(auth_service),
    rate_limit_info: dict = Depends(rate_limiter)
):
    """
    Get user profile with authentication and rate limiting
    """
    return {
        "user": user,
        "rate_limit": rate_limit_info,
        "message": "Secure profile accessed successfully"
    }

@app.delete("/secure/admin/users/{user_id}", tags=["class-dependencies"])
def delete_user_admin(
    user_id: int,
    admin_user: dict = Depends(PermissionChecker("admin")),
    rate_limit_info: dict = Depends(rate_limiter)
):
    """
    Admin endpoint to delete user - requires admin permission
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user_id == admin_user["id"]:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    deleted_user = users_db.pop(user_id)
    
    return {
        "message": f"User {deleted_user['username']} deleted successfully",
        "deleted_by": admin_user["username"],
        "rate_limit": rate_limit_info
    }

# =============================================================================
# GLOBAL DEPENDENCIES
# =============================================================================

def log_request(
    timestamp: datetime = Depends(get_current_timestamp),
    request_id: str = Depends(get_request_id)
):
    """Global dependency to log all requests"""
    print(f"Request [{request_id}] at {timestamp}")
    return {"logged": True, "request_id": request_id, "timestamp": timestamp}

# Apply global dependency to specific routes
@app.get("/logged/items", dependencies=[Depends(log_request)], tags=["global-dependencies"])
def get_logged_items():
    """
    Get items with automatic request logging
    """
    return {"items": list(items_db.values())}

# =============================================================================
# DEPENDENCY WITH MULTIPLE PARAMETERS
# =============================================================================

def get_filter_params(
    category: Optional[str] = Query(None, description="Filter by category"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    owner_id: Optional[int] = Query(None, ge=1, description="Filter by owner ID")
):
    """Dependency for filtering parameters"""
    filters = {}
    if category:
        filters["category"] = category
    if min_price is not None:
        filters["min_price"] = min_price
    if max_price is not None:
        filters["max_price"] = max_price
    if owner_id:
        filters["owner_id"] = owner_id
    
    return filters

def apply_filters(items: List[dict], filters: dict):
    """Apply filters to items list"""
    filtered_items = items
    
    if "category" in filters:
        filtered_items = [item for item in filtered_items 
                         if item.get("category") == filters["category"]]
    
    if "min_price" in filters:
        filtered_items = [item for item in filtered_items 
                         if item["price"] >= filters["min_price"]]
    
    if "max_price" in filters:
        filtered_items = [item for item in filtered_items 
                         if item["price"] <= filters["max_price"]]
    
    if "owner_id" in filters:
        filtered_items = [item for item in filtered_items 
                         if item["owner_id"] == filters["owner_id"]]
    
    return filtered_items

@app.get("/filtered/items", tags=["complex-dependencies"])
def get_filtered_items(
    filters: dict = Depends(get_filter_params),
    pagination: dict = Depends(common_parameters),
    request_info: dict = Depends(log_request)
):
    """
    Get filtered items with pagination and logging
    """
    all_items = list(items_db.values())
    filtered_items = apply_filters(all_items, filters)
    
    # Apply pagination
    start = pagination["skip"]
    end = start + pagination["limit"]
    paginated_items = filtered_items[start:end]
    
    return {
        "items": paginated_items,
        "filters_applied": filters,
        "pagination": pagination,
        "total_filtered": len(filtered_items),
        "total_items": len(all_items),
        "request_info": request_info
    }

# =============================================================================
# DEPENDENCIES WITH ERROR HANDLING
# =============================================================================

def get_valid_item_id(item_id: int):
    """Dependency that validates item exists"""
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} not found"
        )
    return item_id

def get_item_with_owner_check(
    item_id: int = Depends(get_valid_item_id),
    user: dict = Depends(auth_service)
):
    """Dependency that checks item ownership"""
    item = items_db[item_id]
    if item["owner_id"] != user["id"] and user["role"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only access your own items"
        )
    return item

@app.get("/secure/items/{item_id}", tags=["error-handling-dependencies"])
def get_secure_item(item: dict = Depends(get_item_with_owner_check)):
    """
    Get item with ownership validation
    """
    return {"item": item, "message": "Item access granted"}

@app.put("/secure/items/{item_id}", tags=["error-handling-dependencies"])
def update_secure_item(
    new_name: str,
    item: dict = Depends(get_item_with_owner_check)
):
    """
    Update item with ownership validation
    """
    item["name"] = new_name
    items_db[item["id"]] = item
    
    return {"message": "Item updated successfully", "item": item}

# =============================================================================
# DEPENDENCY OVERRIDE FOR TESTING
# =============================================================================

def get_test_user():
    """Test dependency that returns a mock user"""
    return {"id": 999, "username": "test_user", "role": "admin", "active": True}

# This dependency can be overridden in tests
@app.get("/test/current-user", tags=["testing"])
def get_current_user_test(user: dict = Depends(auth_service)):
    """
    Get current user - can be overridden in tests
    """
    return {"current_user": user}

# Example of how to override dependency in tests:
# app.dependency_overrides[auth_service] = get_test_user

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Dependencies Features Demonstrated:

1. **Basic Dependencies**:
   - Simple function dependencies
   - Parameter extraction
   - Common utilities

2. **Parameterized Dependencies**:
   - Dependencies with arguments
   - Factory pattern for dependencies
   - Role-based validation

3. **Sub-dependencies**:
   - Dependencies that depend on other dependencies
   - Repository pattern
   - Database connection simulation

4. **Class-based Dependencies**:
   - Callable classes as dependencies
   - Stateful dependencies
   - Service classes

5. **Global Dependencies**:
   - Applied to multiple routes
   - Request logging
   - Cross-cutting concerns

6. **Complex Dependencies**:
   - Multiple parameter dependencies
   - Filter and pagination
   - Composed functionality

7. **Error Handling**:
   - Dependencies that raise exceptions
   - Validation dependencies
   - Permission checking

8. **Security Dependencies**:
   - Authentication
   - Authorization
   - Rate limiting

Key Benefits of Dependencies:
- **Code Reuse**: Share common logic across endpoints
- **Separation of Concerns**: Modular, focused functionality
- **Testing**: Easy to mock and override
- **Security**: Centralized authentication/authorization
- **Validation**: Consistent parameter validation
- **Performance**: Dependency caching and optimization

Testing with dependencies:
- Override dependencies in tests
- Mock external services
- Test individual dependency functions
- Integration testing with real dependencies

Example usage:
- Authentication: Protect routes with user validation
- Pagination: Common pagination across multiple endpoints
- Database: Repository pattern for data access
- Validation: Parameter and business rule validation
- Logging: Request tracking and monitoring
- Rate Limiting: API usage control
- Permissions: Role-based access control

Headers for testing authentication:
Authorization: Bearer user_token_123
Authorization: Bearer admin_token_456
"""