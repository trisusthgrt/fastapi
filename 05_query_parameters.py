"""
FastAPI - Query Parameters
==========================

This file demonstrates various uses of query parameters in FastAPI:
- Basic query parameters
- Optional parameters with defaults
- Type conversion and validation
- Multiple parameter types
- Query parameter validation with Query()
- List parameters
- Boolean parameters

Run with: uvicorn 05_query_parameters:app --reload
"""

from fastapi import FastAPI, Query, HTTPException
from typing import Optional, List, Union
from enum import Enum
import datetime

app = FastAPI(title="Query Parameters Demo", version="1.0.0")

# Sample data
fake_items_db = [
    {"id": 1, "name": "Laptop", "price": 999.99, "category": "electronics", "in_stock": True},
    {"id": 2, "name": "Book", "price": 19.99, "category": "books", "in_stock": True},
    {"id": 3, "name": "Headphones", "price": 199.99, "category": "electronics", "in_stock": False},
    {"id": 4, "name": "Notebook", "price": 5.99, "category": "books", "in_stock": True},
    {"id": 5, "name": "Smartphone", "price": 699.99, "category": "electronics", "in_stock": True},
]

# =============================================================================
# BASIC QUERY PARAMETERS
# =============================================================================

@app.get("/items")
def read_items(skip: int = 0, limit: int = 10):
    """
    Basic pagination with query parameters
    
    - **skip**: Number of items to skip (default: 0)
    - **limit**: Maximum number of items to return (default: 10)
    """
    return {
        "items": fake_items_db[skip : skip + limit],
        "skip": skip,
        "limit": limit,
        "total": len(fake_items_db)
    }

@app.get("/search")
def search_items(q: Optional[str] = None):
    """
    Optional query parameter for search
    
    - **q**: Search query (optional)
    """
    if q is None:
        return {"message": "No search query provided", "items": fake_items_db}
    
    filtered_items = [
        item for item in fake_items_db 
        if q.lower() in item["name"].lower()
    ]
    
    return {
        "query": q,
        "items": filtered_items,
        "count": len(filtered_items)
    }

# =============================================================================
# QUERY PARAMETERS WITH VALIDATION
# =============================================================================

@app.get("/items/validated")
def read_items_validated(
    skip: int = Query(0, ge=0, description="Number of items to skip"),
    limit: int = Query(10, ge=1, le=100, description="Limit of items to return"),
    sort_by: str = Query("id", regex="^(id|name|price)$", description="Field to sort by")
):
    """
    Query parameters with validation using Query()
    
    - **skip**: Must be >= 0
    - **limit**: Must be between 1 and 100
    - **sort_by**: Must be one of: id, name, price
    """
    # Sort items
    if sort_by == "name":
        sorted_items = sorted(fake_items_db, key=lambda x: x["name"])
    elif sort_by == "price":
        sorted_items = sorted(fake_items_db, key=lambda x: x["price"])
    else:  # id (default)
        sorted_items = sorted(fake_items_db, key=lambda x: x["id"])
    
    return {
        "items": sorted_items[skip : skip + limit],
        "skip": skip,
        "limit": limit,
        "sort_by": sort_by,
        "total": len(fake_items_db)
    }

# =============================================================================
# MULTIPLE QUERY PARAMETER TYPES
# =============================================================================

@app.get("/products/filter")
def filter_products(
    category: Optional[str] = None,
    min_price: Optional[float] = Query(None, ge=0, description="Minimum price"),
    max_price: Optional[float] = Query(None, ge=0, description="Maximum price"),
    in_stock: Optional[bool] = None,
    sort_order: str = Query("asc", regex="^(asc|desc)$")
):
    """
    Advanced filtering with multiple parameter types
    
    - **category**: Filter by category
    - **min_price**: Minimum price filter
    - **max_price**: Maximum price filter  
    - **in_stock**: Filter by stock status
    - **sort_order**: Sort order (asc or desc)
    """
    filtered_items = fake_items_db.copy()
    
    # Apply filters
    if category:
        filtered_items = [item for item in filtered_items if item["category"] == category]
    
    if min_price is not None:
        filtered_items = [item for item in filtered_items if item["price"] >= min_price]
    
    if max_price is not None:
        filtered_items = [item for item in filtered_items if item["price"] <= max_price]
    
    if in_stock is not None:
        filtered_items = [item for item in filtered_items if item["in_stock"] == in_stock]
    
    # Sort
    filtered_items.sort(key=lambda x: x["price"], reverse=(sort_order == "desc"))
    
    return {
        "items": filtered_items,
        "filters": {
            "category": category,
            "min_price": min_price,
            "max_price": max_price,
            "in_stock": in_stock,
            "sort_order": sort_order
        },
        "count": len(filtered_items)
    }

# =============================================================================
# LIST QUERY PARAMETERS
# =============================================================================

@app.get("/items/by-ids")
def get_items_by_ids(
    ids: List[int] = Query([], description="List of item IDs"),
    include_out_of_stock: bool = Query(False, description="Include out of stock items")
):
    """
    Query parameter that accepts a list of values
    
    Example: /items/by-ids?ids=1&ids=3&ids=5
    Or: /items/by-ids?ids=1,3,5 (comma-separated, needs custom parsing)
    
    - **ids**: List of item IDs to retrieve
    - **include_out_of_stock**: Whether to include out of stock items
    """
    if not ids:
        return {"message": "No IDs provided", "items": []}
    
    found_items = []
    for item in fake_items_db:
        if item["id"] in ids:
            if include_out_of_stock or item["in_stock"]:
                found_items.append(item)
    
    missing_ids = [id for id in ids if id not in [item["id"] for item in fake_items_db]]
    
    return {
        "requested_ids": ids,
        "found_items": found_items,
        "missing_ids": missing_ids,
        "include_out_of_stock": include_out_of_stock
    }

@app.get("/items/by-categories")
def get_items_by_categories(
    categories: List[str] = Query([], description="List of categories"),
    limit_per_category: int = Query(10, ge=1, le=50)
):
    """
    Multiple categories with limit per category
    
    Example: /items/by-categories?categories=electronics&categories=books
    """
    if not categories:
        return {"message": "No categories provided", "items": []}
    
    result = {}
    for category in categories:
        category_items = [
            item for item in fake_items_db 
            if item["category"] == category
        ][:limit_per_category]
        result[category] = category_items
    
    total_items = sum(len(items) for items in result.values())
    
    return {
        "categories": categories,
        "items_by_category": result,
        "limit_per_category": limit_per_category,
        "total_items": total_items
    }

# =============================================================================
# BOOLEAN AND ENUM QUERY PARAMETERS
# =============================================================================

class SortField(str, Enum):
    id = "id"
    name = "name"
    price = "price"
    category = "category"

@app.get("/items/advanced-sort")
def advanced_sort(
    sort_by: SortField = Query(SortField.id, description="Field to sort by"),
    descending: bool = Query(False, description="Sort in descending order"),
    include_description: bool = Query(False, description="Include item descriptions"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(5, ge=1, le=20, description="Items per page")
):
    """
    Advanced sorting and pagination with enum and boolean parameters
    """
    # Calculate skip value from page
    skip = (page - 1) * page_size
    
    # Sort items
    sorted_items = sorted(
        fake_items_db, 
        key=lambda x: x[sort_by.value], 
        reverse=descending
    )
    
    # Paginate
    paginated_items = sorted_items[skip:skip + page_size]
    
    # Add descriptions if requested
    if include_description:
        for item in paginated_items:
            item["description"] = f"This is a {item['name']} in the {item['category']} category."
    
    total_pages = (len(fake_items_db) + page_size - 1) // page_size
    
    return {
        "items": paginated_items,
        "pagination": {
            "page": page,
            "page_size": page_size,
            "total_items": len(fake_items_db),
            "total_pages": total_pages,
            "has_next": page < total_pages,
            "has_previous": page > 1
        },
        "sorting": {
            "sort_by": sort_by,
            "descending": descending
        },
        "options": {
            "include_description": include_description
        }
    }

# =============================================================================
# COMPLEX QUERY PARAMETER COMBINATIONS
# =============================================================================

@app.get("/analytics/sales")
def get_sales_analytics(
    start_date: Optional[str] = Query(None, regex=r"\d{4}-\d{2}-\d{2}", description="Start date (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, regex=r"\d{4}-\d{2}-\d{2}", description="End date (YYYY-MM-DD)"),
    categories: List[str] = Query([], description="Categories to include"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    group_by: str = Query("day", regex="^(day|week|month)$"),
    include_totals: bool = Query(True, description="Include summary totals")
):
    """
    Complex analytics endpoint with multiple query parameter types
    """
    # Validate date range
    if start_date and end_date:
        try:
            start = datetime.datetime.strptime(start_date, "%Y-%m-%d")
            end = datetime.datetime.strptime(end_date, "%Y-%m-%d")
            if start > end:
                raise HTTPException(status_code=400, detail="Start date must be before end date")
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    
    # Validate price range
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(status_code=400, detail="Min price cannot be greater than max price")
    
    # Filter items based on criteria
    filtered_items = fake_items_db.copy()
    
    if categories:
        filtered_items = [item for item in filtered_items if item["category"] in categories]
    
    if min_price is not None:
        filtered_items = [item for item in filtered_items if item["price"] >= min_price]
    
    if max_price is not None:
        filtered_items = [item for item in filtered_items if item["price"] <= max_price]
    
    # Generate mock analytics data
    analytics = {
        "filters": {
            "date_range": {"start": start_date, "end": end_date},
            "categories": categories,
            "price_range": {"min": min_price, "max": max_price},
            "group_by": group_by
        },
        "data": {
            "items_analyzed": len(filtered_items),
            "total_value": sum(item["price"] for item in filtered_items),
            "avg_price": sum(item["price"] for item in filtered_items) / len(filtered_items) if filtered_items else 0,
            "categories_breakdown": {}
        }
    }
    
    # Category breakdown
    for item in filtered_items:
        cat = item["category"]
        if cat not in analytics["data"]["categories_breakdown"]:
            analytics["data"]["categories_breakdown"][cat] = {"count": 0, "total_value": 0}
        analytics["data"]["categories_breakdown"][cat]["count"] += 1
        analytics["data"]["categories_breakdown"][cat]["total_value"] += item["price"]
    
    if include_totals:
        analytics["totals"] = {
            "total_categories": len(analytics["data"]["categories_breakdown"]),
            "average_category_value": sum(
                cat["total_value"] for cat in analytics["data"]["categories_breakdown"].values()
            ) / len(analytics["data"]["categories_breakdown"]) if analytics["data"]["categories_breakdown"] else 0
        }
    
    return analytics

# =============================================================================
# STRING QUERY PARAMETERS WITH ADVANCED VALIDATION
# =============================================================================

@app.get("/users/search")
def search_users(
    username: Optional[str] = Query(
        None,
        min_length=3,
        max_length=20,
        regex="^[a-zA-Z0-9_-]+$",
        description="Username to search for"
    ),
    email: Optional[str] = Query(
        None,
        regex=r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$",
        description="Email to search for"
    ),
    full_name: Optional[str] = Query(
        None,
        min_length=2,
        max_length=50,
        description="Full name to search for"
    ),
    exact_match: bool = Query(False, description="Use exact matching instead of partial")
):
    """
    User search with string validation and matching options
    """
    # Mock user data
    mock_users = [
        {"id": 1, "username": "john_doe", "email": "john@example.com", "full_name": "John Doe"},
        {"id": 2, "username": "jane-smith", "email": "jane.smith@company.com", "full_name": "Jane Smith"},
        {"id": 3, "username": "bob_wilson", "email": "bob@test.org", "full_name": "Bob Wilson"},
    ]
    
    if not any([username, email, full_name]):
        return {"message": "At least one search parameter is required", "users": []}
    
    filtered_users = mock_users.copy()
    
    if username:
        if exact_match:
            filtered_users = [u for u in filtered_users if u["username"] == username]
        else:
            filtered_users = [u for u in filtered_users if username.lower() in u["username"].lower()]
    
    if email:
        if exact_match:
            filtered_users = [u for u in filtered_users if u["email"] == email]
        else:
            filtered_users = [u for u in filtered_users if email.lower() in u["email"].lower()]
    
    if full_name:
        if exact_match:
            filtered_users = [u for u in filtered_users if u["full_name"] == full_name]
        else:
            filtered_users = [u for u in filtered_users if full_name.lower() in u["full_name"].lower()]
    
    return {
        "search_criteria": {
            "username": username,
            "email": email,
            "full_name": full_name,
            "exact_match": exact_match
        },
        "users": filtered_users,
        "count": len(filtered_users)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Query Parameter Features Demonstrated:

1. **Basic Parameters**: Optional with defaults
2. **Type Conversion**: Automatic int/float/bool conversion
3. **Validation with Query()**: ge, le, min_length, max_length, regex
4. **List Parameters**: Multiple values for same parameter
5. **Enum Parameters**: Predefined valid values
6. **Boolean Parameters**: True/false conversion
7. **Complex Filtering**: Multiple parameters working together
8. **Pagination**: Skip/limit patterns
9. **Validation Errors**: Automatic error responses
10. **Advanced Validation**: Date formats, email patterns

Test URLs to try:
- /items?skip=5&limit=3 (basic pagination)
- /search?q=laptop (optional parameter)
- /items/validated?skip=0&limit=50&sort_by=price (validation)
- /products/filter?category=electronics&min_price=100&in_stock=true (filtering)
- /items/by-ids?ids=1&ids=3&ids=5 (list parameters)
- /items/advanced-sort?sort_by=price&descending=true&page=2 (enum + boolean)
- /analytics/sales?start_date=2024-01-01&categories=electronics&categories=books (complex)
- /users/search?username=john&exact_match=false (string validation)

Invalid examples that will return errors:
- /items/validated?skip=-1 (violates ge=0)
- /items/validated?limit=200 (violates le=100)
- /items/validated?sort_by=invalid (not in regex pattern)
- /analytics/sales?start_date=invalid-date (invalid date format)
- /users/search?email=invalid-email (doesn't match email regex)
"""