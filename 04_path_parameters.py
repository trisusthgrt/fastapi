"""
FastAPI - Path Parameters
=========================

This file demonstrates various ways to use path parameters in FastAPI:
- Basic path parameters
- Type validation
- Enums for path parameters
- Path parameter validation
- Multiple path parameters
- Path converters

Run with: uvicorn 04_path_parameters:app --reload
"""

from fastapi import FastAPI, Path, HTTPException
from enum import Enum
from typing import Optional
import datetime

app = FastAPI(title="Path Parameters Demo", version="1.0.0")

# =============================================================================
# BASIC PATH PARAMETERS
# =============================================================================

@app.get("/items/{item_id}")
def read_item(item_id: int):
    """
    Basic path parameter with automatic type conversion
    """
    return {"item_id": item_id, "type": type(item_id).__name__}

@app.get("/users/{user_id}")
def read_user(user_id: str):
    """
    String path parameter
    """
    return {"user_id": user_id, "type": type(user_id).__name__}

# =============================================================================
# PATH PARAMETERS WITH VALIDATION
# =============================================================================

@app.get("/items/{item_id}/validated")
def read_item_validated(
    item_id: int = Path(..., title="The ID of the item", ge=1, le=1000)
):
    """
    Path parameter with validation constraints
    
    - **item_id**: Must be between 1 and 1000
    """
    return {
        "item_id": item_id,
        "message": f"Item {item_id} is valid!"
    }

@app.get("/products/{product_id}/reviews/{review_id}")
def read_product_review(
    product_id: int = Path(..., title="Product ID", ge=1),
    review_id: int = Path(..., title="Review ID", ge=1)
):
    """
    Multiple path parameters with validation
    """
    return {
        "product_id": product_id,
        "review_id": review_id,
        "review": f"Review {review_id} for product {product_id}"
    }

# =============================================================================
# ENUM PATH PARAMETERS
# =============================================================================

class ModelName(str, Enum):
    """
    Enum for predefined model names
    """
    alexnet = "alexnet"
    resnet = "resnet"
    lenet = "lenet"

@app.get("/models/{model_name}")
def get_model(model_name: ModelName):
    """
    Path parameter using Enum for validation
    """
    if model_name == ModelName.alexnet:
        return {"model_name": model_name, "message": "Deep Learning FTW!"}
    
    if model_name.value == "lenet":
        return {"model_name": model_name, "message": "LeCNN all the images"}
    
    return {"model_name": model_name, "message": "Have some residuals"}

class UserRole(str, Enum):
    """
    User role enumeration
    """
    admin = "admin"
    moderator = "moderator"
    user = "user"
    guest = "guest"

@app.get("/users/{user_id}/role/{role}")
def get_user_by_role(
    user_id: int = Path(..., ge=1),
    role: UserRole = Path(..., title="User role")
):
    """
    Multiple path parameters with one being an enum
    """
    return {
        "user_id": user_id,
        "role": role,
        "permissions": {
            UserRole.admin: ["read", "write", "delete", "admin"],
            UserRole.moderator: ["read", "write", "moderate"],
            UserRole.user: ["read", "write"],
            UserRole.guest: ["read"]
        }.get(role, [])
    }

# =============================================================================
# PATH PARAMETERS WITH COMPLEX VALIDATION
# =============================================================================

@app.get("/files/{file_path:path}")
def read_file(file_path: str):
    """
    Path parameter that can contain slashes (path converter)
    
    Example: /files/home/user/documents/file.txt
    """
    return {
        "file_path": file_path,
        "segments": file_path.split("/"),
        "filename": file_path.split("/")[-1] if "/" in file_path else file_path,
        "directory": "/".join(file_path.split("/")[:-1]) if "/" in file_path else ""
    }

@app.get("/api/v{version}/{endpoint}")
def versioned_endpoint(
    version: int = Path(..., title="API Version", ge=1, le=3),
    endpoint: str = Path(..., title="Endpoint name", min_length=1, max_length=50)
):
    """
    Versioned API endpoint
    """
    return {
        "version": version,
        "endpoint": endpoint,
        "full_path": f"/api/v{version}/{endpoint}",
        "supported_versions": [1, 2, 3]
    }

# =============================================================================
# DATE AND TIME PATH PARAMETERS
# =============================================================================

@app.get("/reports/{year}/{month}/{day}")
def get_daily_report(
    year: int = Path(..., title="Year", ge=2020, le=2030),
    month: int = Path(..., title="Month", ge=1, le=12),
    day: int = Path(..., title="Day", ge=1, le=31)
):
    """
    Date-based path parameters with validation
    """
    try:
        date = datetime.date(year, month, day)
        return {
            "date": date.isoformat(),
            "weekday": date.strftime("%A"),
            "quarter": f"Q{(month-1)//3 + 1}",
            "is_weekend": date.weekday() >= 5
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=f"Invalid date: {e}")

# =============================================================================
# NUMERIC VALIDATION EXAMPLES
# =============================================================================

@app.get("/temperature/{celsius}")
def convert_temperature(
    celsius: float = Path(..., title="Temperature in Celsius", ge=-273.15, le=1000.0)
):
    """
    Temperature conversion with scientific limits
    """
    fahrenheit = (celsius * 9/5) + 32
    kelvin = celsius + 273.15
    
    return {
        "celsius": celsius,
        "fahrenheit": round(fahrenheit, 2),
        "kelvin": round(kelvin, 2),
        "state": "absolute_zero" if celsius == -273.15 else "normal"
    }

@app.get("/fibonacci/{n}")
def fibonacci_number(
    n: int = Path(..., title="Fibonacci sequence position", ge=0, le=50)
):
    """
    Calculate Fibonacci number at position n
    """
    def fib(num):
        if num <= 1:
            return num
        return fib(num - 1) + fib(num - 2)
    
    result = fib(n)
    return {
        "position": n,
        "fibonacci_number": result,
        "sequence_up_to_n": [fib(i) for i in range(n + 1)]
    }

# =============================================================================
# STRING VALIDATION EXAMPLES
# =============================================================================

@app.get("/username/{username}")
def validate_username(
    username: str = Path(
        ..., 
        title="Username",
        description="Username must be 3-20 characters, alphanumeric and underscores only",
        min_length=3,
        max_length=20,
        regex="^[a-zA-Z0-9_]+$"
    )
):
    """
    Username validation with regex pattern
    """
    return {
        "username": username,
        "length": len(username),
        "valid": True,
        "profile_url": f"/users/{username}"
    }

@app.get("/hashtag/{tag}")
def get_hashtag(
    tag: str = Path(
        ...,
        title="Hashtag",
        description="Hashtag without the # symbol",
        min_length=1,
        max_length=50,
        regex="^[a-zA-Z0-9_]+$"
    )
):
    """
    Social media hashtag handler
    """
    return {
        "hashtag": f"#{tag}",
        "search_url": f"/search?hashtag={tag}",
        "trending": tag.lower() in ["python", "fastapi", "coding", "tech"],
        "character_count": len(tag)
    }

# =============================================================================
# COMBINED PATH AND QUERY PARAMETERS
# =============================================================================

@app.get("/categories/{category_id}/products/{product_id}")
def get_product_in_category(
    category_id: int = Path(..., title="Category ID", ge=1),
    product_id: int = Path(..., title="Product ID", ge=1),
    include_reviews: bool = False,
    include_specs: bool = False
):
    """
    Get product within a category with optional additional data
    """
    product_data = {
        "category_id": category_id,
        "product_id": product_id,
        "name": f"Product {product_id}",
        "category": f"Category {category_id}"
    }
    
    if include_reviews:
        product_data["reviews"] = [
            {"id": 1, "rating": 5, "comment": "Great product!"},
            {"id": 2, "rating": 4, "comment": "Good value for money"}
        ]
    
    if include_specs:
        product_data["specifications"] = {
            "weight": "1.2kg",
            "dimensions": "30x20x5 cm",
            "color": "Black"
        }
    
    return product_data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Path Parameter Features Demonstrated:

1. **Basic Type Conversion**: Automatic int/str/float conversion
2. **Validation with Path()**: ge, le, min_length, max_length constraints
3. **Enums**: Predefined valid values
4. **Path Converter**: Using {param:path} for paths with slashes
5. **Regex Validation**: Pattern matching for strings
6. **Multiple Parameters**: Complex URL structures
7. **Error Handling**: Automatic validation errors
8. **Documentation**: Rich API docs with parameter descriptions

Test URLs to try:
- /items/42 (basic integer)
- /items/999/validated (validation)
- /models/alexnet (enum)
- /files/path/to/file.txt (path converter)
- /reports/2024/12/25 (date parameters)
- /temperature/25.5 (float with validation)
- /username/john_doe123 (string with regex)
- /categories/1/products/5?include_reviews=true (combined)

Invalid examples that will return errors:
- /items/0/validated (violates ge=1)
- /models/invalidmodel (not in enum)
- /temperature/-300 (below absolute zero)
- /username/a (too short)
- /username/user-name (invalid characters)
"""