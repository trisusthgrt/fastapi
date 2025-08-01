"""
FastAPI - Status Codes & Headers
================================

This file demonstrates how to work with HTTP status codes and headers in FastAPI:
- Using status codes from the status module
- Custom status codes
- Response headers
- Error responses with proper status codes
- Conditional status codes
- Custom response classes

Run with: uvicorn 08_status_codes:app --reload
"""

from fastapi import FastAPI, HTTPException, Response, Header, status, Depends
from fastapi.responses import JSONResponse, PlainTextResponse, HTMLResponse
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
import json

app = FastAPI(title="Status Codes & Headers Demo", version="1.0.0")

# Sample data
items_db = {
    1: {"id": 1, "name": "Laptop", "price": 999.99, "created_at": "2024-01-01T10:00:00"},
    2: {"id": 2, "name": "Mouse", "price": 29.99, "created_at": "2024-01-01T11:00:00"},
}

users_db = {
    1: {"id": 1, "username": "john", "email": "john@example.com", "active": True},
    2: {"id": 2, "username": "jane", "email": "jane@example.com", "active": False},
}

# =============================================================================
# BASIC STATUS CODES
# =============================================================================

class Item(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0)

class ItemResponse(BaseModel):
    id: int
    name: str
    price: float
    created_at: datetime

@app.get("/items/{item_id}", status_code=status.HTTP_200_OK, tags=["basic"])
def get_item(item_id: int):
    """
    Get an item by ID - returns 200 OK by default
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    item = items_db[item_id].copy()
    item["created_at"] = datetime.fromisoformat(item["created_at"])
    return item

@app.post("/items/", status_code=status.HTTP_201_CREATED, response_model=ItemResponse, tags=["basic"])
def create_item(item: Item):
    """
    Create a new item - returns 201 Created
    """
    new_id = max(items_db.keys()) + 1 if items_db else 1
    new_item = {
        "id": new_id,
        "name": item.name,
        "price": item.price,
        "created_at": datetime.now().isoformat()
    }
    
    items_db[new_id] = new_item
    
    # Return with datetime object for response model
    response_item = new_item.copy()
    response_item["created_at"] = datetime.fromisoformat(response_item["created_at"])
    return response_item

@app.put("/items/{item_id}", status_code=status.HTTP_200_OK, tags=["basic"])
def update_item(item_id: int, item: Item):
    """
    Update an existing item - returns 200 OK if item exists
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    items_db[item_id].update({
        "name": item.name,
        "price": item.price
    })
    
    updated_item = items_db[item_id].copy()
    updated_item["created_at"] = datetime.fromisoformat(updated_item["created_at"])
    return updated_item

@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["basic"])
def delete_item(item_id: int):
    """
    Delete an item - returns 204 No Content
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    del items_db[item_id]
    # 204 responses should not have a body
    return Response(status_code=status.HTTP_204_NO_CONTENT)

# =============================================================================
# CONDITIONAL STATUS CODES
# =============================================================================

@app.put("/items/{item_id}/upsert", tags=["conditional"])
def upsert_item(item_id: int, item: Item, response: Response):
    """
    Update or create an item - returns different status codes based on operation
    """
    if item_id in items_db:
        # Update existing item
        items_db[item_id].update({
            "name": item.name,
            "price": item.price
        })
        response.status_code = status.HTTP_200_OK
        message = "Item updated successfully"
        updated_item = items_db[item_id].copy()
        updated_item["created_at"] = datetime.fromisoformat(updated_item["created_at"])
        return {"message": message, "item": updated_item}
    else:
        # Create new item
        new_item = {
            "id": item_id,
            "name": item.name,
            "price": item.price,
            "created_at": datetime.now().isoformat()
        }
        items_db[item_id] = new_item
        response.status_code = status.HTTP_201_CREATED
        message = "Item created successfully"
        new_item["created_at"] = datetime.fromisoformat(new_item["created_at"])
        return {"message": message, "item": new_item}

@app.patch("/users/{user_id}/activate", tags=["conditional"])
def toggle_user_activation(user_id: int, response: Response):
    """
    Toggle user activation status - returns different status based on action
    """
    if user_id not in users_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with id {user_id} not found"
        )
    
    user = users_db[user_id]
    if user["active"]:
        user["active"] = False
        response.status_code = status.HTTP_200_OK
        message = "User deactivated"
    else:
        user["active"] = True
        response.status_code = status.HTTP_200_OK
        message = "User activated"
    
    return {"message": message, "user": user}

# =============================================================================
# CUSTOM RESPONSE HEADERS
# =============================================================================

@app.get("/items/{item_id}/with-headers", tags=["headers"])
def get_item_with_headers(item_id: int, response: Response):
    """
    Get item with custom response headers
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    item = items_db[item_id].copy()
    item["created_at"] = datetime.fromisoformat(item["created_at"])
    
    # Add custom headers
    response.headers["X-Item-ID"] = str(item_id)
    response.headers["X-Item-Name"] = item["name"]
    response.headers["X-Cache-Control"] = "max-age=300"
    response.headers["X-Last-Modified"] = item["created_at"].isoformat()
    response.headers["X-API-Version"] = "1.0"
    
    return item

@app.post("/items/{item_id}/process", tags=["headers"])
def process_item(item_id: int, response: Response):
    """
    Process an item and return processing information in headers
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with id {item_id} not found"
        )
    
    # Simulate processing
    processing_time = 1.23  # seconds
    processing_id = f"proc_{item_id}_{int(datetime.now().timestamp())}"
    
    # Add processing information to headers
    response.headers["X-Processing-Time"] = f"{processing_time}s"
    response.headers["X-Processing-ID"] = processing_id
    response.headers["X-Processor-Version"] = "2.1.0"
    response.headers["X-Queue-Position"] = "completed"
    
    response.status_code = status.HTTP_202_ACCEPTED
    
    return {
        "message": "Item processing completed",
        "item_id": item_id,
        "processing_id": processing_id,
        "processing_time": processing_time
    }

# =============================================================================
# REQUEST HEADERS
# =============================================================================

@app.get("/items/", tags=["request-headers"])
def get_items_with_headers(
    user_agent: Optional[str] = Header(None),
    accept_language: Optional[str] = Header(None, alias="accept-language"),
    x_request_id: Optional[str] = Header(None, alias="x-request-id"),
    authorization: Optional[str] = Header(None)
):
    """
    Get items and log request headers
    """
    # Process items
    items = []
    for item_data in items_db.values():
        item = item_data.copy()
        item["created_at"] = datetime.fromisoformat(item["created_at"])
        items.append(item)
    
    # Return items with header information
    return {
        "items": items,
        "request_info": {
            "user_agent": user_agent,
            "accept_language": accept_language,
            "request_id": x_request_id,
            "has_auth": bool(authorization),
            "total_items": len(items)
        }
    }

@app.post("/items/secure", tags=["request-headers"])
def create_secure_item(
    item: Item,
    authorization: str = Header(..., description="Bearer token required"),
    x_api_key: str = Header(..., alias="x-api-key", description="API key required")
):
    """
    Create item with required headers (simulated security)
    """
    # Simple header validation (in real app, implement proper auth)
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    if len(x_api_key) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid API key format"
        )
    
    # Create item
    new_id = max(items_db.keys()) + 1 if items_db else 1
    new_item = {
        "id": new_id,
        "name": item.name,
        "price": item.price,
        "created_at": datetime.now().isoformat()
    }
    
    items_db[new_id] = new_item
    
    response_item = new_item.copy()
    response_item["created_at"] = datetime.fromisoformat(response_item["created_at"])
    
    return {
        "message": "Secure item created successfully",
        "item": response_item,
        "security_info": {
            "auth_type": "Bearer",
            "api_key_valid": True
        }
    }

# =============================================================================
# ERROR RESPONSES WITH PROPER STATUS CODES
# =============================================================================

class ErrorDetail(BaseModel):
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)

@app.get("/items/{item_id}/validate", tags=["errors"])
def validate_item_access(item_id: int, user_id: Optional[int] = None):
    """
    Validate item access with proper error responses
    """
    # Check if item exists
    if item_id not in items_db:
        error_detail = ErrorDetail(
            error_code="ITEM_NOT_FOUND",
            message=f"Item with id {item_id} does not exist",
            details={"item_id": item_id, "available_items": list(items_db.keys())}
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_detail.dict()
        )
    
    # Check if user is provided
    if user_id is None:
        error_detail = ErrorDetail(
            error_code="USER_REQUIRED",
            message="User ID is required for item access validation",
            details={"required_parameter": "user_id"}
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_detail.dict()
        )
    
    # Check if user exists
    if user_id not in users_db:
        error_detail = ErrorDetail(
            error_code="USER_NOT_FOUND",
            message=f"User with id {user_id} does not exist",
            details={"user_id": user_id, "available_users": list(users_db.keys())}
        )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=error_detail.dict()
        )
    
    # Check if user is active
    user = users_db[user_id]
    if not user["active"]:
        error_detail = ErrorDetail(
            error_code="USER_INACTIVE",
            message="User account is inactive",
            details={"user_id": user_id, "username": user["username"]}
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=error_detail.dict()
        )
    
    # All validations passed
    item = items_db[item_id].copy()
    item["created_at"] = datetime.fromisoformat(item["created_at"])
    
    return {
        "message": "Access validated successfully",
        "item": item,
        "user": user,
        "access_granted": True
    }

# =============================================================================
# CUSTOM RESPONSE CLASSES
# =============================================================================

@app.get("/items/{item_id}/json", response_class=JSONResponse, tags=["custom-responses"])
def get_item_json(item_id: int):
    """
    Return item as JSON with custom formatting
    """
    if item_id not in items_db:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"error": "Item not found", "item_id": item_id}
        )
    
    item = items_db[item_id].copy()
    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content={
            "success": True,
            "data": item,
            "meta": {
                "retrieved_at": datetime.now().isoformat(),
                "api_version": "1.0"
            }
        },
        headers={"X-Custom-Header": "JSON Response"}
    )

@app.get("/items/{item_id}/text", response_class=PlainTextResponse, tags=["custom-responses"])
def get_item_text(item_id: int):
    """
    Return item information as plain text
    """
    if item_id not in items_db:
        return PlainTextResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=f"Item {item_id} not found"
        )
    
    item = items_db[item_id]
    content = f"Item ID: {item['id']}\nName: {item['name']}\nPrice: ${item['price']}\nCreated: {item['created_at']}"
    
    return PlainTextResponse(
        status_code=status.HTTP_200_OK,
        content=content,
        headers={"X-Content-Type": "plain-text"}
    )

@app.get("/items/{item_id}/html", response_class=HTMLResponse, tags=["custom-responses"])
def get_item_html(item_id: int):
    """
    Return item information as HTML
    """
    if item_id not in items_db:
        return HTMLResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content="<html><body><h1>404 - Item Not Found</h1></body></html>"
        )
    
    item = items_db[item_id]
    html_content = f"""
    <html>
        <head><title>Item {item['id']}</title></head>
        <body>
            <h1>{item['name']}</h1>
            <p><strong>Price:</strong> ${item['price']}</p>
            <p><strong>Created:</strong> {item['created_at']}</p>
            <p><strong>ID:</strong> {item['id']}</p>
        </body>
    </html>
    """
    
    return HTMLResponse(
        status_code=status.HTTP_200_OK,
        content=html_content,
        headers={"X-Content-Type": "text/html"}
    )

# =============================================================================
# BULK OPERATIONS WITH APPROPRIATE STATUS CODES
# =============================================================================

class BulkOperationResult(BaseModel):
    success_count: int
    error_count: int
    total_count: int
    errors: List[Dict[str, Any]]
    successful_ids: List[int]

@app.delete("/items/bulk", status_code=status.HTTP_207_MULTI_STATUS, tags=["bulk"])
def bulk_delete_items(item_ids: List[int], response: Response):
    """
    Bulk delete items - returns 207 Multi-Status for partial success
    """
    if not item_ids:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No item IDs provided"
        )
    
    successful_ids = []
    errors = []
    
    for item_id in item_ids:
        if item_id in items_db:
            del items_db[item_id]
            successful_ids.append(item_id)
        else:
            errors.append({
                "item_id": item_id,
                "error": "Item not found",
                "error_code": "NOT_FOUND"
            })
    
    result = BulkOperationResult(
        success_count=len(successful_ids),
        error_count=len(errors),
        total_count=len(item_ids),
        errors=errors,
        successful_ids=successful_ids
    )
    
    # Set appropriate status code
    if len(errors) == 0:
        response.status_code = status.HTTP_200_OK
    elif len(successful_ids) == 0:
        response.status_code = status.HTTP_400_BAD_REQUEST
    else:
        response.status_code = status.HTTP_207_MULTI_STATUS
    
    return result

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Status Codes & Headers Features Demonstrated:

1. **HTTP Status Codes**:
   - 200 OK (default for GET)
   - 201 Created (for successful POST)
   - 204 No Content (for DELETE)
   - 400 Bad Request (validation errors)
   - 401 Unauthorized (missing auth)
   - 403 Forbidden (insufficient permissions)
   - 404 Not Found (resource doesn't exist)
   - 207 Multi-Status (bulk operations)

2. **Custom Response Headers**:
   - X-prefixed custom headers
   - Cache control headers
   - Processing information
   - API versioning headers

3. **Request Headers**:
   - Reading standard headers (User-Agent, Accept-Language)
   - Custom headers (X-API-Key, X-Request-ID)
   - Authorization headers
   - Header validation

4. **Error Handling**:
   - Structured error responses
   - Appropriate status codes for different error types
   - Detailed error information

5. **Custom Response Classes**:
   - JSONResponse with custom formatting
   - PlainTextResponse for text output
   - HTMLResponse for web content

6. **Conditional Status Codes**:
   - Different codes based on operation outcome
   - Response status manipulation

Common HTTP Status Codes:
- 200 OK: Request successful
- 201 Created: Resource created successfully
- 204 No Content: Successful request with no response body
- 400 Bad Request: Invalid request data
- 401 Unauthorized: Authentication required
- 403 Forbidden: Access denied
- 404 Not Found: Resource not found
- 422 Unprocessable Entity: Validation error
- 500 Internal Server Error: Server error

Test the endpoints:
- GET /items/1 (200 OK)
- POST /items/ (201 Created)
- DELETE /items/1 (204 No Content)
- GET /items/999 (404 Not Found)
- GET /items/1/with-headers (custom headers)
- POST /items/secure (required headers)
- GET /items/1/validate?user_id=999 (various error codes)
- DELETE /items/bulk (207 Multi-Status)
"""