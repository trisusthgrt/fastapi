"""
FastAPI - Response Models
=========================

This file demonstrates how to define and use response models in FastAPI:
- Basic response models
- Response model validation
- Multiple response models
- Partial responses
- Response model inheritance
- Custom serialization
- Response filtering

Run with: uvicorn 07_response_models:app --reload
"""

from fastapi import FastAPI, HTTPException, Query, Path
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Union, Any
from datetime import datetime, date
from enum import Enum

app = FastAPI(title="Response Models Demo", version="1.0.0")

# Sample data
users_db = {
    1: {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com",
        "full_name": "John Doe",
        "hashed_password": "secret_hash_123",
        "is_active": True,
        "created_at": "2024-01-01T10:00:00",
        "last_login": "2024-01-15T14:30:00",
        "profile": {
            "bio": "Software developer",
            "location": "San Francisco",
            "website": "https://johndoe.dev"
        }
    },
    2: {
        "id": 2,
        "username": "jane_smith",
        "email": "jane@example.com",
        "full_name": "Jane Smith",
        "hashed_password": "secret_hash_456",
        "is_active": True,
        "created_at": "2024-01-02T09:00:00",
        "last_login": "2024-01-16T16:45:00",
        "profile": {
            "bio": "UX Designer",
            "location": "New York",
            "website": "https://janesmith.design"
        }
    }
}

# =============================================================================
# BASIC RESPONSE MODELS
# =============================================================================

class UserProfile(BaseModel):
    """User profile information"""
    bio: Optional[str] = None
    location: Optional[str] = None
    website: Optional[str] = None

class UserResponse(BaseModel):
    """Response model for user data (excludes sensitive information)"""
    id: int
    username: str
    email: str
    full_name: str
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    profile: Optional[UserProfile] = None

class UserCreateRequest(BaseModel):
    """Request model for creating a user"""
    username: str = Field(..., min_length=3, max_length=20)
    email: str = Field(..., regex=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    full_name: str = Field(..., min_length=1, max_length=100)
    password: str = Field(..., min_length=8)

@app.get("/users/{user_id}", response_model=UserResponse, tags=["basic"])
def get_user(user_id: int = Path(..., ge=1)):
    """
    Get a user by ID - automatically excludes sensitive data like password
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = users_db[user_id].copy()
    # Convert string dates to datetime objects
    user_data["created_at"] = datetime.fromisoformat(user_data["created_at"])
    if user_data["last_login"]:
        user_data["last_login"] = datetime.fromisoformat(user_data["last_login"])
    
    return user_data

@app.post("/users/", response_model=UserResponse, tags=["basic"])
def create_user(user: UserCreateRequest):
    """
    Create a new user - response excludes the password
    """
    # Generate new user ID
    new_id = max(users_db.keys()) + 1 if users_db else 1
    
    # Create user data (in real app, hash the password)
    user_data = {
        "id": new_id,
        "username": user.username,
        "email": user.email,
        "full_name": user.full_name,
        "hashed_password": f"hashed_{user.password}",  # Don't do this in real apps!
        "is_active": True,
        "created_at": datetime.now(),
        "last_login": None,
        "profile": None
    }
    
    # Store in "database"
    users_db[new_id] = {
        **user_data,
        "created_at": user_data["created_at"].isoformat(),
        "last_login": None
    }
    
    return user_data

# =============================================================================
# MULTIPLE RESPONSE MODELS
# =============================================================================

class UserSummary(BaseModel):
    """Minimal user information for lists"""
    id: int
    username: str
    full_name: str
    is_active: bool

class UserDetail(UserResponse):
    """Extended user information"""
    registration_days: Optional[int] = None
    total_logins: Optional[int] = None

class UsersListResponse(BaseModel):
    """Response for user list endpoints"""
    users: List[UserSummary]
    total: int
    page: int
    page_size: int
    has_next: bool

@app.get("/users/", response_model=UsersListResponse, tags=["multiple"])
def get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    active_only: bool = Query(True)
):
    """
    Get users list with pagination - uses different response model
    """
    # Filter users
    filtered_users = []
    for user_data in users_db.values():
        if not active_only or user_data["is_active"]:
            filtered_users.append({
                "id": user_data["id"],
                "username": user_data["username"],
                "full_name": user_data["full_name"],
                "is_active": user_data["is_active"]
            })
    
    # Pagination
    start = (page - 1) * page_size
    end = start + page_size
    paginated_users = filtered_users[start:end]
    
    return {
        "users": paginated_users,
        "total": len(filtered_users),
        "page": page,
        "page_size": page_size,
        "has_next": end < len(filtered_users)
    }

@app.get("/users/{user_id}/details", response_model=UserDetail, tags=["multiple"])
def get_user_details(user_id: int = Path(..., ge=1)):
    """
    Get detailed user information - uses extended response model
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = users_db[user_id].copy()
    # Convert string dates to datetime objects
    created_at = datetime.fromisoformat(user_data["created_at"])
    user_data["created_at"] = created_at
    if user_data["last_login"]:
        user_data["last_login"] = datetime.fromisoformat(user_data["last_login"])
    
    # Add computed fields
    user_data["registration_days"] = (datetime.now() - created_at).days
    user_data["total_logins"] = 42  # Mock data
    
    return user_data

# =============================================================================
# CONDITIONAL RESPONSE MODELS
# =============================================================================

class ProductBase(BaseModel):
    """Base product information"""
    id: int
    name: str
    price: float
    category: str

class ProductWithStock(ProductBase):
    """Product with stock information"""
    stock_quantity: int
    low_stock_alert: bool

class ProductWithDetails(ProductBase):
    """Product with detailed information"""
    description: str
    specifications: Dict[str, Any]
    images: List[str]

# Union type for multiple possible responses
ProductResponse = Union[ProductBase, ProductWithStock, ProductWithDetails]

@app.get("/products/{product_id}", response_model=ProductResponse, tags=["conditional"])
def get_product(
    product_id: int = Path(..., ge=1),
    include_stock: bool = Query(False),
    include_details: bool = Query(False)
):
    """
    Get product with conditional response model based on query parameters
    """
    # Mock product data
    base_product = {
        "id": product_id,
        "name": f"Product {product_id}",
        "price": 99.99,
        "category": "electronics"
    }
    
    if include_details:
        return {
            **base_product,
            "description": "This is a detailed product description",
            "specifications": {
                "weight": "1.2kg",
                "dimensions": "30x20x5cm",
                "warranty": "2 years"
            },
            "images": [
                "https://example.com/image1.jpg",
                "https://example.com/image2.jpg"
            ]
        }
    elif include_stock:
        return {
            **base_product,
            "stock_quantity": 50,
            "low_stock_alert": False
        }
    else:
        return base_product

# =============================================================================
# RESPONSE MODEL WITH EXCLUSIONS
# =============================================================================

class UserWithSensitiveData(BaseModel):
    """User model that might contain sensitive data"""
    id: int
    username: str
    email: str
    full_name: str
    hashed_password: str
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    profile: Optional[UserProfile] = None
    admin_notes: Optional[str] = None
    internal_id: Optional[str] = None

@app.get(
    "/users/{user_id}/admin", 
    response_model=UserWithSensitiveData,
    response_model_exclude={"hashed_password", "admin_notes", "internal_id"},
    tags=["exclusions"]
)
def get_user_admin_view(user_id: int = Path(..., ge=1)):
    """
    Admin endpoint that excludes certain sensitive fields from response
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = users_db[user_id].copy()
    user_data["created_at"] = datetime.fromisoformat(user_data["created_at"])
    if user_data["last_login"]:
        user_data["last_login"] = datetime.fromisoformat(user_data["last_login"])
    
    # Add admin-specific fields
    user_data["admin_notes"] = "This user is in good standing"
    user_data["internal_id"] = f"INT_{user_id}_XYZ"
    
    return user_data

@app.get(
    "/users/{user_id}/public",
    response_model=UserWithSensitiveData,
    response_model_include={"id", "username", "full_name", "profile"},
    tags=["exclusions"]
)
def get_user_public_view(user_id: int = Path(..., ge=1)):
    """
    Public endpoint that only includes specific fields in response
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    return users_db[user_id]

# =============================================================================
# RESPONSE MODEL INHERITANCE
# =============================================================================

class BaseResponse(BaseModel):
    """Base response with common fields"""
    success: bool = True
    timestamp: datetime = Field(default_factory=datetime.now)
    message: Optional[str] = None

class DataResponse(BaseResponse):
    """Response that includes data"""
    data: Any

class ErrorResponse(BaseResponse):
    """Response for errors"""
    success: bool = False
    error_code: str
    error_details: Optional[Dict[str, Any]] = None

class PaginatedResponse(DataResponse):
    """Paginated response"""
    pagination: Dict[str, Any]

@app.get("/api/users", response_model=PaginatedResponse, tags=["inheritance"])
def api_get_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100)
):
    """
    API endpoint with structured response using inheritance
    """
    # Get users (simplified)
    all_users = [
        {
            "id": user_data["id"],
            "username": user_data["username"],
            "full_name": user_data["full_name"]
        }
        for user_data in users_db.values()
    ]
    
    # Pagination
    start = (page - 1) * page_size
    end = start + page_size
    paginated_users = all_users[start:end]
    
    return {
        "success": True,
        "message": "Users retrieved successfully",
        "data": paginated_users,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total": len(all_users),
            "total_pages": (len(all_users) + page_size - 1) // page_size,
            "has_next": end < len(all_users),
            "has_previous": page > 1
        }
    }

# =============================================================================
# CUSTOM SERIALIZATION
# =============================================================================

class UserWithCustomSerialization(BaseModel):
    """User model with custom serialization"""
    id: int
    username: str
    email: str
    full_name: str
    is_active: bool
    created_at: datetime
    days_since_registration: Optional[int] = None
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }
    
    @classmethod
    def from_db_user(cls, db_user: dict):
        """Create from database user data"""
        created_at = datetime.fromisoformat(db_user["created_at"])
        return cls(
            id=db_user["id"],
            username=db_user["username"],
            email=db_user["email"],
            full_name=db_user["full_name"],
            is_active=db_user["is_active"],
            created_at=created_at,
            days_since_registration=(datetime.now() - created_at).days
        )

@app.get("/users/{user_id}/custom", response_model=UserWithCustomSerialization, tags=["custom"])
def get_user_custom_serialization(user_id: int = Path(..., ge=1)):
    """
    Get user with custom serialization
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    return UserWithCustomSerialization.from_db_user(users_db[user_id])

# =============================================================================
# RESPONSE STATUS AND HEADERS
# =============================================================================

from fastapi import Response, status

@app.post("/users/{user_id}/activate", response_model=UserResponse, tags=["status"])
def activate_user(user_id: int = Path(..., ge=1), response: Response):
    """
    Activate a user with custom response status
    """
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    
    user_data = users_db[user_id].copy()
    if user_data["is_active"]:
        response.status_code = status.HTTP_200_OK
        message = "User was already active"
    else:
        user_data["is_active"] = True
        users_db[user_id]["is_active"] = True
        response.status_code = status.HTTP_200_OK
        message = "User activated successfully"
    
    # Add custom header
    response.headers["X-User-Status"] = "active"
    
    # Convert dates
    user_data["created_at"] = datetime.fromisoformat(user_data["created_at"])
    if user_data["last_login"]:
        user_data["last_login"] = datetime.fromisoformat(user_data["last_login"])
    
    return user_data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Response Models Features Demonstrated:

1. **Basic Response Models**: Exclude sensitive data automatically
2. **Multiple Response Models**: Different models for different endpoints
3. **Conditional Responses**: Union types for varying response structures
4. **Response Exclusions**: response_model_exclude parameter
5. **Response Inclusions**: response_model_include parameter
6. **Model Inheritance**: Structured response hierarchies
7. **Custom Serialization**: Custom JSON encoders and factory methods
8. **Response Status**: Custom status codes and headers
9. **Nested Models**: Complex response structures
10. **Computed Fields**: Add calculated fields to responses

Key Benefits:
- **Data Security**: Automatically exclude sensitive fields
- **Documentation**: Automatic OpenAPI schema generation
- **Validation**: Response data validation
- **Type Safety**: IDE support and type checking
- **Consistency**: Standardized response formats
- **Flexibility**: Multiple response formats per endpoint

Test endpoints:
- GET /users/1 (basic response model)
- GET /users/ (paginated list response)
- GET /users/1/details (extended response)
- GET /products/1?include_stock=true (conditional response)
- GET /users/1/admin (excluded fields)
- GET /users/1/public (included fields only)
- GET /api/users (structured response with inheritance)
- POST /users/1/activate (custom status and headers)

The response models ensure:
- Sensitive data (like passwords) is never exposed
- Consistent API responses
- Automatic documentation generation
- Type safety and validation
- Flexible response formats based on client needs
"""