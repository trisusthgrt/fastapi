"""
FastAPI - Data Validation
=========================

This file demonstrates comprehensive data validation in FastAPI using Pydantic:
- Field validation with constraints
- Custom validators
- Root validators
- Validation for different data types
- Complex validation scenarios
- Validation error handling

Run with: uvicorn 09_validation:app --reload
"""

from fastapi import FastAPI, HTTPException, Query, Path, Body
from pydantic import BaseModel, Field, validator, root_validator, EmailStr, HttpUrl, constr, conint, confloat, conlist
from typing import Optional, List, Dict, Union, Any
from datetime import datetime, date
from enum import Enum
import re
from decimal import Decimal

app = FastAPI(title="Data Validation Demo", version="1.0.0")

# =============================================================================
# BASIC FIELD VALIDATION
# =============================================================================

class UserRegistration(BaseModel):
    """User registration with basic field validation"""
    username: constr(min_length=3, max_length=20, regex=r'^[a-zA-Z0-9_]+$')
    email: EmailStr
    age: conint(ge=13, le=120)  # Age must be between 13 and 120
    height: confloat(gt=0, le=3.0)  # Height in meters
    website: Optional[HttpUrl] = None
    tags: conlist(str, min_items=1, max_items=5)  # 1-5 tags required
    
    class Config:
        schema_extra = {
            "example": {
                "username": "john_doe",
                "email": "john@example.com",
                "age": 25,
                "height": 1.75,
                "website": "https://johndoe.com",
                "tags": ["developer", "python", "fastapi"]
            }
        }

@app.post("/users/register", tags=["basic-validation"])
def register_user(user: UserRegistration):
    """Register a user with basic field validation"""
    return {"message": "User registered successfully", "user": user}

# =============================================================================
# CUSTOM VALIDATORS
# =============================================================================

class ProductCreate(BaseModel):
    """Product creation with custom validators"""
    name: str = Field(..., min_length=1, max_length=100)
    sku: str = Field(..., description="Stock Keeping Unit")
    price: Decimal = Field(..., decimal_places=2, max_digits=10)
    description: Optional[str] = Field(None, max_length=1000)
    category: str
    tags: List[str] = Field(default_factory=list)
    
    @validator('sku')
    def validate_sku(cls, v):
        """Validate SKU format: 3 letters followed by 3-6 digits"""
        if not re.match(r'^[A-Z]{3}\d{3,6}$', v):
            raise ValueError('SKU must be 3 uppercase letters followed by 3-6 digits (e.g., ABC123)')
        return v
    
    @validator('price')
    def validate_price(cls, v):
        """Validate price is positive and reasonable"""
        if v <= 0:
            raise ValueError('Price must be positive')
        if v > Decimal('1000000'):
            raise ValueError('Price cannot exceed $1,000,000')
        return v
    
    @validator('category')
    def validate_category(cls, v):
        """Validate category is from allowed list"""
        allowed_categories = ['electronics', 'clothing', 'books', 'home', 'sports', 'toys']
        if v.lower() not in allowed_categories:
            raise ValueError(f'Category must be one of: {", ".join(allowed_categories)}')
        return v.lower()
    
    @validator('tags')
    def validate_tags(cls, v):
        """Validate tags are unique and properly formatted"""
        if len(v) != len(set(v)):
            raise ValueError('Tags must be unique')
        
        for tag in v:
            if not re.match(r'^[a-zA-Z0-9_-]+$', tag):
                raise ValueError('Tags can only contain letters, numbers, hyphens, and underscores')
            if len(tag) < 2 or len(tag) > 20:
                raise ValueError('Each tag must be between 2 and 20 characters')
        
        return v

@app.post("/products/", tags=["custom-validation"])
def create_product(product: ProductCreate):
    """Create a product with custom validation"""
    return {"message": "Product created successfully", "product": product}

# =============================================================================
# ROOT VALIDATORS
# =============================================================================

class EventCreate(BaseModel):
    """Event creation with root validators for cross-field validation"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    start_date: date
    end_date: date
    start_time: str = Field(..., regex=r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$')  # HH:MM format
    end_time: str = Field(..., regex=r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$')
    max_attendees: Optional[int] = Field(None, ge=1, le=10000)
    min_attendees: Optional[int] = Field(None, ge=1)
    price: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    early_bird_price: Optional[Decimal] = Field(None, ge=0, decimal_places=2)
    early_bird_deadline: Optional[date] = None
    
    @root_validator
    def validate_dates(cls, values):
        """Validate date and time relationships"""
        start_date = values.get('start_date')
        end_date = values.get('end_date')
        start_time = values.get('start_time')
        end_time = values.get('end_time')
        
        if start_date and end_date:
            if start_date > end_date:
                raise ValueError('Start date must be before or equal to end date')
            
            # If same day, validate times
            if start_date == end_date and start_time and end_time:
                if start_time >= end_time:
                    raise ValueError('Start time must be before end time for same-day events')
        
        return values
    
    @root_validator
    def validate_attendees(cls, values):
        """Validate attendee constraints"""
        min_attendees = values.get('min_attendees')
        max_attendees = values.get('max_attendees')
        
        if min_attendees and max_attendees:
            if min_attendees > max_attendees:
                raise ValueError('Minimum attendees cannot exceed maximum attendees')
        
        return values
    
    @root_validator
    def validate_pricing(cls, values):
        """Validate pricing and early bird constraints"""
        price = values.get('price')
        early_bird_price = values.get('early_bird_price')
        early_bird_deadline = values.get('early_bird_deadline')
        start_date = values.get('start_date')
        
        if early_bird_price and not price:
            raise ValueError('Regular price is required when early bird price is set')
        
        if early_bird_price and price and early_bird_price >= price:
            raise ValueError('Early bird price must be less than regular price')
        
        if early_bird_deadline and start_date:
            if early_bird_deadline >= start_date:
                raise ValueError('Early bird deadline must be before event start date')
        
        if early_bird_price and not early_bird_deadline:
            raise ValueError('Early bird deadline is required when early bird price is set')
        
        return values

@app.post("/events/", tags=["root-validation"])
def create_event(event: EventCreate):
    """Create an event with comprehensive cross-field validation"""
    return {"message": "Event created successfully", "event": event}

# =============================================================================
# CONDITIONAL VALIDATION
# =============================================================================

class UserType(str, Enum):
    student = "student"
    teacher = "teacher"
    admin = "admin"

class UserProfile(BaseModel):
    """User profile with conditional validation based on user type"""
    user_type: UserType
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    email: EmailStr
    
    # Student-specific fields
    student_id: Optional[str] = None
    grade_level: Optional[int] = Field(None, ge=1, le=12)
    
    # Teacher-specific fields
    employee_id: Optional[str] = None
    department: Optional[str] = None
    subjects: Optional[List[str]] = None
    
    # Admin-specific fields
    admin_level: Optional[int] = Field(None, ge=1, le=5)
    permissions: Optional[List[str]] = None
    
    @root_validator
    def validate_user_type_fields(cls, values):
        """Validate required fields based on user type"""
        user_type = values.get('user_type')
        
        if user_type == UserType.student:
            if not values.get('student_id'):
                raise ValueError('student_id is required for students')
            if not values.get('grade_level'):
                raise ValueError('grade_level is required for students')
            # Clear non-student fields
            values['employee_id'] = None
            values['department'] = None
            values['subjects'] = None
            values['admin_level'] = None
            values['permissions'] = None
            
        elif user_type == UserType.teacher:
            if not values.get('employee_id'):
                raise ValueError('employee_id is required for teachers')
            if not values.get('department'):
                raise ValueError('department is required for teachers')
            if not values.get('subjects') or len(values.get('subjects', [])) == 0:
                raise ValueError('subjects list is required for teachers')
            # Clear non-teacher fields
            values['student_id'] = None
            values['grade_level'] = None
            values['admin_level'] = None
            values['permissions'] = None
            
        elif user_type == UserType.admin:
            if not values.get('employee_id'):
                raise ValueError('employee_id is required for admins')
            if not values.get('admin_level'):
                raise ValueError('admin_level is required for admins')
            if not values.get('permissions') or len(values.get('permissions', [])) == 0:
                raise ValueError('permissions list is required for admins')
            # Clear non-admin fields
            values['student_id'] = None
            values['grade_level'] = None
            values['department'] = None
            values['subjects'] = None
        
        return values
    
    @validator('student_id')
    def validate_student_id(cls, v, values):
        """Validate student ID format"""
        if v and not re.match(r'^S\d{6}$', v):
            raise ValueError('Student ID must be in format S######')
        return v
    
    @validator('employee_id')
    def validate_employee_id(cls, v, values):
        """Validate employee ID format"""
        if v and not re.match(r'^E\d{4}$', v):
            raise ValueError('Employee ID must be in format E####')
        return v

@app.post("/profiles/", tags=["conditional-validation"])
def create_user_profile(profile: UserProfile):
    """Create a user profile with conditional validation"""
    return {"message": "User profile created successfully", "profile": profile}

# =============================================================================
# NESTED MODEL VALIDATION
# =============================================================================

class Address(BaseModel):
    """Address with validation"""
    street: str = Field(..., min_length=1, max_length=200)
    city: str = Field(..., min_length=1, max_length=100)
    state: str = Field(..., min_length=2, max_length=2, description="Two-letter state code")
    zip_code: str = Field(..., regex=r'^\d{5}(-\d{4})?$', description="ZIP code (##### or #####-####)")
    country: str = Field(default="US", min_length=2, max_length=2, description="Two-letter country code")
    
    @validator('state')
    def validate_state(cls, v):
        """Validate US state codes"""
        us_states = {
            'AL', 'AK', 'AZ', 'AR', 'CA', 'CO', 'CT', 'DE', 'FL', 'GA',
            'HI', 'ID', 'IL', 'IN', 'IA', 'KS', 'KY', 'LA', 'ME', 'MD',
            'MA', 'MI', 'MN', 'MS', 'MO', 'MT', 'NE', 'NV', 'NH', 'NJ',
            'NM', 'NY', 'NC', 'ND', 'OH', 'OK', 'OR', 'PA', 'RI', 'SC',
            'SD', 'TN', 'TX', 'UT', 'VT', 'VA', 'WA', 'WV', 'WI', 'WY'
        }
        if v.upper() not in us_states:
            raise ValueError(f'Invalid US state code: {v}')
        return v.upper()

class Contact(BaseModel):
    """Contact information with validation"""
    email: EmailStr
    phone: str = Field(..., regex=r'^\+?1?\d{9,15}$', description="Phone number")
    emergency_contact: Optional[str] = Field(None, regex=r'^\+?1?\d{9,15}$')
    
    @validator('phone', 'emergency_contact')
    def validate_phone_format(cls, v):
        """Standardize phone number format"""
        if v:
            # Remove all non-digits
            digits_only = re.sub(r'\D', '', v)
            if len(digits_only) == 10:
                return f"+1{digits_only}"
            elif len(digits_only) == 11 and digits_only.startswith('1'):
                return f"+{digits_only}"
        return v

class CustomerRegistration(BaseModel):
    """Customer registration with nested validation"""
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    birth_date: date
    address: Address
    contact: Contact
    preferences: Dict[str, Union[str, bool, int]] = Field(default_factory=dict)
    
    @validator('birth_date')
    def validate_age(cls, v):
        """Validate customer is at least 18 years old"""
        today = date.today()
        age = today.year - v.year - ((today.month, today.day) < (v.month, v.day))
        if age < 18:
            raise ValueError('Customer must be at least 18 years old')
        if age > 120:
            raise ValueError('Invalid birth date')
        return v
    
    @root_validator
    def validate_contact_address_consistency(cls, values):
        """Ensure contact and address information is consistent"""
        address = values.get('address')
        contact = values.get('contact')
        
        if address and contact:
            # Example: Check if phone number area code matches state (simplified)
            state = address.state if hasattr(address, 'state') else None
            phone = contact.phone if hasattr(contact, 'phone') else None
            
            # This is a simplified example - real validation would be more complex
            if state == 'CA' and phone and not phone.startswith('+1'):
                # Could add more sophisticated area code validation here
                pass
        
        return values

@app.post("/customers/register", tags=["nested-validation"])
def register_customer(customer: CustomerRegistration):
    """Register a customer with nested model validation"""
    return {"message": "Customer registered successfully", "customer": customer}

# =============================================================================
# QUERY PARAMETER VALIDATION
# =============================================================================

class SortOrder(str, Enum):
    asc = "asc"
    desc = "desc"

class FilterType(str, Enum):
    all = "all"
    active = "active"
    inactive = "inactive"

@app.get("/items/search", tags=["query-validation"])
def search_items(
    query: str = Query(..., min_length=1, max_length=100, description="Search query"),
    page: int = Query(1, ge=1, le=1000, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    sort_by: str = Query("name", regex="^(name|price|created_at)$", description="Sort field"),
    sort_order: SortOrder = Query(SortOrder.asc, description="Sort order"),
    filter_type: FilterType = Query(FilterType.all, description="Filter type"),
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    categories: List[str] = Query([], description="Categories to filter by"),
    created_after: Optional[date] = Query(None, description="Created after date"),
    created_before: Optional[date] = Query(None, description="Created before date")
):
    """
    Search items with comprehensive query parameter validation
    """
    # Validate price range
    if min_price is not None and max_price is not None:
        if min_price > max_price:
            raise HTTPException(
                status_code=400,
                detail="min_price cannot be greater than max_price"
            )
    
    # Validate date range
    if created_after and created_before:
        if created_after > created_before:
            raise HTTPException(
                status_code=400,
                detail="created_after cannot be after created_before"
            )
    
    # Validate categories
    valid_categories = ['electronics', 'clothing', 'books', 'home', 'sports']
    invalid_categories = [cat for cat in categories if cat not in valid_categories]
    if invalid_categories:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid categories: {invalid_categories}. Valid options: {valid_categories}"
        )
    
    return {
        "query": query,
        "pagination": {"page": page, "page_size": page_size},
        "sorting": {"sort_by": sort_by, "sort_order": sort_order},
        "filters": {
            "filter_type": filter_type,
            "price_range": {"min": min_price, "max": max_price},
            "categories": categories,
            "date_range": {"after": created_after, "before": created_before}
        },
        "message": "Search parameters validated successfully"
    }

# =============================================================================
# VALIDATION ERROR HANDLING
# =============================================================================

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Custom validation error handler with detailed error information
    """
    errors = []
    for error in exc.errors():
        error_detail = {
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"],
            "input": error.get("input"),
        }
        errors.append(error_detail)
    
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "message": "The request contains invalid data",
            "details": errors,
            "total_errors": len(errors)
        }
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Data Validation Features Demonstrated:

1. **Field Validation**:
   - constr, conint, confloat, conlist for constraints
   - EmailStr, HttpUrl for specific formats
   - regex patterns for custom formats
   - min/max length, value constraints

2. **Custom Validators**:
   - @validator decorator for single field validation
   - Complex business logic validation
   - Value transformation and normalization

3. **Root Validators**:
   - @root_validator for cross-field validation
   - Date range validation
   - Conditional requirements
   - Data consistency checks

4. **Conditional Validation**:
   - Different validation rules based on other fields
   - User type-specific requirements
   - Dynamic field requirements

5. **Nested Validation**:
   - Validation across nested models
   - Complex object validation
   - Relationship validation

6. **Query Parameter Validation**:
   - URL parameter validation
   - Enum validation
   - Range validation
   - Custom validation logic

7. **Error Handling**:
   - Custom validation error responses
   - Detailed error information
   - User-friendly error messages

Example test data:

Valid Product:
{
  "name": "Gaming Laptop",
  "sku": "LAP123456",
  "price": "1299.99",
  "description": "High-performance gaming laptop",
  "category": "electronics",
  "tags": ["gaming", "laptop", "high-performance"]
}

Valid Event:
{
  "title": "Python Workshop",
  "description": "Learn Python programming",
  "start_date": "2024-03-01",
  "end_date": "2024-03-01",
  "start_time": "09:00",
  "end_time": "17:00",
  "max_attendees": 50,
  "min_attendees": 10,
  "price": "99.99",
  "early_bird_price": "79.99",
  "early_bird_deadline": "2024-02-15"
}

The validation system provides:
- Type safety and data integrity
- Clear error messages
- Business rule enforcement
- Data standardization
- Security through input validation
"""