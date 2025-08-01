"""
FastAPI - Request Body & Pydantic Models
========================================

This file demonstrates how to handle request bodies in FastAPI using Pydantic models:
- Basic Pydantic models
- Nested models
- Field validation
- Optional fields
- Complex data types
- Model inheritance
- Request body with path and query parameters

Run with: uvicorn 06_request_body:app --reload
"""

from fastapi import FastAPI, HTTPException, Body, Path, Query
from pydantic import BaseModel, Field, EmailStr, validator, root_validator
from typing import Optional, List, Dict, Union, Set
from datetime import datetime, date
from enum import Enum
import re

app = FastAPI(title="Request Body & Models Demo", version="1.0.0")

# =============================================================================
# BASIC PYDANTIC MODELS
# =============================================================================

class Item(BaseModel):
    """
    Basic item model
    """
    name: str
    description: Optional[str] = None
    price: float
    tax: Optional[float] = None

class User(BaseModel):
    """
    Basic user model
    """
    username: str
    email: str
    full_name: Optional[str] = None
    disabled: bool = False

@app.post("/items/", tags=["basic"])
def create_item(item: Item):
    """
    Create an item using a basic Pydantic model
    """
    item_dict = item.dict()
    if item.tax:
        price_with_tax = item.price + item.tax
        item_dict.update({"price_with_tax": price_with_tax})
    return item_dict

@app.post("/users/", tags=["basic"])
def create_user(user: User):
    """
    Create a user using a basic Pydantic model
    """
    return {"message": "User created successfully", "user": user}

# =============================================================================
# MODELS WITH FIELD VALIDATION
# =============================================================================

class Product(BaseModel):
    """
    Product model with field validation
    """
    name: str = Field(..., min_length=1, max_length=100, description="Product name")
    description: Optional[str] = Field(None, max_length=500, description="Product description")
    price: float = Field(..., gt=0, description="Product price must be greater than 0")
    category: str = Field(..., regex="^[a-zA-Z0-9_-]+$", description="Category name")
    tags: List[str] = Field(default_factory=list, description="Product tags")
    weight: Optional[float] = Field(None, gt=0, le=1000, description="Weight in kg")
    dimensions: Optional[Dict[str, float]] = Field(None, description="Dimensions in cm")
    
    class Config:
        schema_extra = {
            "example": {
                "name": "Laptop Pro",
                "description": "High-performance laptop for professionals",
                "price": 1299.99,
                "category": "electronics",
                "tags": ["laptop", "professional", "high-performance"],
                "weight": 1.8,
                "dimensions": {"length": 35.5, "width": 24.2, "height": 1.9}
            }
        }

@app.post("/products/", tags=["validation"])
def create_product(product: Product):
    """
    Create a product with field validation
    """
    return {"message": "Product created successfully", "product": product}

# =============================================================================
# MODELS WITH CUSTOM VALIDATORS
# =============================================================================

class CustomerRegistration(BaseModel):
    """
    Customer registration with custom validators
    """
    username: str = Field(..., min_length=3, max_length=20)
    email: str = Field(..., regex=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    password: str = Field(..., min_length=8)
    confirm_password: str
    age: int = Field(..., ge=18, le=120)
    phone: Optional[str] = Field(None, regex=r"^\+?1?\d{9,15}$")
    
    @validator('username')
    def validate_username(cls, v):
        if not re.match(r'^[a-zA-Z0-9_]+$', v):
            raise ValueError('Username can only contain letters, numbers, and underscores')
        return v
    
    @validator('password')
    def validate_password(cls, v):
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'\d', v):
            raise ValueError('Password must contain at least one digit')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Password must contain at least one special character')
        return v
    
    @root_validator
    def validate_passwords_match(cls, values):
        password = values.get('password')
        confirm_password = values.get('confirm_password')
        if password and confirm_password and password != confirm_password:
            raise ValueError('Passwords do not match')
        return values

@app.post("/register/", tags=["validation"])
def register_customer(customer: CustomerRegistration):
    """
    Register a customer with comprehensive validation
    """
    # In a real app, you would hash the password and save to database
    customer_dict = customer.dict()
    # Remove sensitive data from response
    del customer_dict['password']
    del customer_dict['confirm_password']
    
    return {"message": "Customer registered successfully", "customer": customer_dict}

# =============================================================================
# NESTED MODELS
# =============================================================================

class Address(BaseModel):
    """
    Address model for nested structures
    """
    street: str = Field(..., min_length=1, max_length=200)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=2, max_length=50)
    postal_code: str = Field(..., regex=r'^\d{5}(-\d{4})?$')
    country: str = Field(default="USA", max_length=50)

class ContactInfo(BaseModel):
    """
    Contact information model
    """
    email: str = Field(..., regex=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    phone: Optional[str] = Field(None, regex=r"^\+?1?\d{9,15}$")
    website: Optional[str] = Field(None, regex=r"^https?://.+")

class Company(BaseModel):
    """
    Company model with nested structures
    """
    name: str = Field(..., min_length=1, max_length=200)
    industry: str = Field(..., min_length=1, max_length=100)
    employees: int = Field(..., ge=1, le=1000000)
    founded_year: int = Field(..., ge=1800, le=datetime.now().year)
    address: Address
    contact: ContactInfo
    departments: List[str] = Field(default_factory=list)
    is_public: bool = False
    annual_revenue: Optional[float] = Field(None, ge=0)

@app.post("/companies/", tags=["nested"])
def create_company(company: Company):
    """
    Create a company with nested models
    """
    return {"message": "Company created successfully", "company": company}

# =============================================================================
# MODELS WITH ENUMS AND ADVANCED TYPES
# =============================================================================

class Priority(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    urgent = "urgent"

class Status(str, Enum):
    pending = "pending"
    in_progress = "in_progress"
    completed = "completed"
    cancelled = "cancelled"

class TaskType(str, Enum):
    bug_fix = "bug_fix"
    feature = "feature"
    maintenance = "maintenance"
    documentation = "documentation"

class Task(BaseModel):
    """
    Task model with enums and advanced types
    """
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Priority = Priority.medium
    status: Status = Status.pending
    task_type: TaskType
    assigned_to: Optional[str] = Field(None, min_length=1, max_length=50)
    due_date: Optional[date] = None
    created_at: datetime = Field(default_factory=datetime.now)
    tags: Set[str] = Field(default_factory=set)
    estimated_hours: Optional[float] = Field(None, gt=0, le=1000)
    
    class Config:
        use_enum_values = True
        schema_extra = {
            "example": {
                "title": "Implement user authentication",
                "description": "Add JWT-based authentication to the API",
                "priority": "high",
                "task_type": "feature",
                "assigned_to": "john_doe",
                "due_date": "2024-02-15",
                "tags": ["authentication", "security", "api"],
                "estimated_hours": 16.5
            }
        }

@app.post("/tasks/", tags=["advanced"])
def create_task(task: Task):
    """
    Create a task with enums and advanced data types
    """
    return {"message": "Task created successfully", "task": task}

# =============================================================================
# MODEL INHERITANCE
# =============================================================================

class BaseUser(BaseModel):
    """
    Base user model for inheritance
    """
    username: str = Field(..., min_length=3, max_length=20)
    email: str = Field(..., regex=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
    full_name: str = Field(..., min_length=1, max_length=100)
    created_at: datetime = Field(default_factory=datetime.now)
    is_active: bool = True

class AdminUser(BaseUser):
    """
    Admin user model inheriting from BaseUser
    """
    permissions: List[str] = Field(default_factory=list)
    access_level: int = Field(..., ge=1, le=10)
    can_manage_users: bool = False
    
class RegularUser(BaseUser):
    """
    Regular user model inheriting from BaseUser
    """
    subscription_type: str = Field(default="free", regex="^(free|premium|enterprise)$")
    last_login: Optional[datetime] = None

@app.post("/admin-users/", tags=["inheritance"])
def create_admin_user(user: AdminUser):
    """
    Create an admin user using model inheritance
    """
    return {"message": "Admin user created successfully", "user": user}

@app.post("/regular-users/", tags=["inheritance"])
def create_regular_user(user: RegularUser):
    """
    Create a regular user using model inheritance
    """
    return {"message": "Regular user created successfully", "user": user}

# =============================================================================
# COMBINING REQUEST BODY WITH PATH AND QUERY PARAMETERS
# =============================================================================

class ItemUpdate(BaseModel):
    """
    Model for updating items
    """
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    price: Optional[float] = Field(None, gt=0)
    tags: Optional[List[str]] = None

@app.put("/items/{item_id}", tags=["combined"])
def update_item(
    item_id: int = Path(..., ge=1, description="The ID of the item to update"),
    item_update: ItemUpdate = Body(...),
    notify_users: bool = Query(False, description="Whether to notify users of the update"),
    update_reason: Optional[str] = Query(None, max_length=200, description="Reason for the update")
):
    """
    Update an item combining path parameters, query parameters, and request body
    """
    # Only update fields that are provided
    update_data = item_update.dict(exclude_unset=True)
    
    return {
        "item_id": item_id,
        "updated_fields": update_data,
        "notify_users": notify_users,
        "update_reason": update_reason,
        "message": f"Item {item_id} updated successfully"
    }

# =============================================================================
# MULTIPLE BODY PARAMETERS
# =============================================================================

class UserProfile(BaseModel):
    bio: Optional[str] = Field(None, max_length=500)
    website: Optional[str] = Field(None, regex=r"^https?://.+")
    location: Optional[str] = Field(None, max_length=100)
    birth_date: Optional[date] = None

class UserSettings(BaseModel):
    theme: str = Field(default="light", regex="^(light|dark|auto)$")
    language: str = Field(default="en", regex="^[a-z]{2}$")
    notifications_enabled: bool = True
    public_profile: bool = False

@app.post("/users/{user_id}/complete-profile", tags=["multiple-body"])
def update_complete_user_profile(
    user_id: int = Path(..., ge=1),
    profile: UserProfile = Body(...),
    settings: UserSettings = Body(...),
    metadata: Dict[str, Union[str, int, bool]] = Body(default_factory=dict)
):
    """
    Update user profile with multiple body parameters
    """
    return {
        "user_id": user_id,
        "profile": profile,
        "settings": settings,
        "metadata": metadata,
        "message": "User profile updated successfully"
    }

# =============================================================================
# SINGULAR VALUES IN BODY
# =============================================================================

@app.post("/items/{item_id}/rating", tags=["singular-body"])
def rate_item(
    item_id: int = Path(..., ge=1),
    rating: float = Body(..., ge=1, le=5, description="Rating from 1 to 5"),
    comment: Optional[str] = Body(None, max_length=500, description="Optional comment")
):
    """
    Rate an item using singular values in request body
    """
    return {
        "item_id": item_id,
        "rating": rating,
        "comment": comment,
        "message": f"Item {item_id} rated {rating} stars"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Request Body & Pydantic Models Features Demonstrated:

1. **Basic Models**: Simple Pydantic models with type hints
2. **Field Validation**: Using Field() with constraints
3. **Custom Validators**: @validator and @root_validator decorators
4. **Nested Models**: Models containing other models
5. **Advanced Types**: Enums, Sets, Dates, Datetimes
6. **Model Inheritance**: Base classes and inheritance
7. **Optional Fields**: Optional and default values
8. **Complex Validation**: Regex patterns, custom logic
9. **Combined Parameters**: Body + Path + Query parameters
10. **Multiple Body Parameters**: Multiple models in one request
11. **Singular Body Values**: Non-model values in request body

Example JSON payloads to test:

Basic Item:
{
  "name": "Laptop",
  "description": "Gaming laptop",
  "price": 1299.99,
  "tax": 130.00
}

Product with validation:
{
  "name": "Laptop Pro",
  "description": "High-performance laptop",
  "price": 1299.99,
  "category": "electronics",
  "tags": ["laptop", "professional"],
  "weight": 1.8,
  "dimensions": {"length": 35.5, "width": 24.2, "height": 1.9}
}

Customer Registration:
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "SecurePass123!",
  "confirm_password": "SecurePass123!",
  "age": 28,
  "phone": "+1234567890"
}

Company with nested models:
{
  "name": "Tech Corp",
  "industry": "Software",
  "employees": 150,
  "founded_year": 2010,
  "address": {
    "street": "123 Tech Street",
    "city": "San Francisco",
    "state": "CA",
    "postal_code": "94105"
  },
  "contact": {
    "email": "contact@techcorp.com",
    "phone": "+1555123456",
    "website": "https://techcorp.com"
  },
  "departments": ["Engineering", "Sales", "Marketing"],
  "is_public": true,
  "annual_revenue": 10000000.0
}

The models provide:
- Automatic validation
- JSON Schema generation
- Interactive documentation
- Type safety
- Error messages
- Data serialization/deserialization
"""