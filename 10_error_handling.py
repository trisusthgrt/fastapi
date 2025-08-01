"""
FastAPI - Error Handling
========================

This file demonstrates comprehensive error handling in FastAPI:
- HTTPException usage
- Custom exception handlers
- Global error handling
- Validation error customization
- Structured error responses
- Error logging and monitoring

Run with: uvicorn 10_error_handling:app --reload
"""

from fastapi import FastAPI, HTTPException, Request, status, Depends
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, ValidationError
from typing import Optional, Dict, Any, List
from datetime import datetime
import logging
import traceback
import uuid

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Error Handling Demo", version="1.0.0")

# Sample data
users_db = {
    1: {"id": 1, "username": "john", "email": "john@example.com", "active": True},
    2: {"id": 2, "username": "jane", "email": "jane@example.com", "active": False},
}

items_db = {
    1: {"id": 1, "name": "Laptop", "price": 999.99, "owner_id": 1},
    2: {"id": 2, "name": "Mouse", "price": 29.99, "owner_id": 1},
    3: {"id": 3, "name": "Keyboard", "price": 79.99, "owner_id": 2},
}

# =============================================================================
# CUSTOM EXCEPTION CLASSES
# =============================================================================

class APIError(Exception):
    """Base API error class"""
    def __init__(self, message: str, error_code: str = None, details: Dict = None):
        self.message = message
        self.error_code = error_code or "GENERIC_ERROR"
        self.details = details or {}
        super().__init__(self.message)

class UserNotFoundError(APIError):
    """User not found error"""
    def __init__(self, user_id: int):
        super().__init__(
            message=f"User with ID {user_id} not found",
            error_code="USER_NOT_FOUND",
            details={"user_id": user_id}
        )

class UserInactiveError(APIError):
    """User inactive error"""
    def __init__(self, user_id: int, username: str):
        super().__init__(
            message=f"User '{username}' is inactive",
            error_code="USER_INACTIVE",
            details={"user_id": user_id, "username": username}
        )

class ItemNotFoundError(APIError):
    """Item not found error"""
    def __init__(self, item_id: int):
        super().__init__(
            message=f"Item with ID {item_id} not found",
            error_code="ITEM_NOT_FOUND",
            details={"item_id": item_id}
        )

class PermissionDeniedError(APIError):
    """Permission denied error"""
    def __init__(self, action: str, resource: str, user_id: int):
        super().__init__(
            message=f"Permission denied for action '{action}' on resource '{resource}'",
            error_code="PERMISSION_DENIED",
            details={"action": action, "resource": resource, "user_id": user_id}
        )

class BusinessLogicError(APIError):
    """Business logic validation error"""
    def __init__(self, message: str, details: Dict = None):
        super().__init__(
            message=message,
            error_code="BUSINESS_LOGIC_ERROR",
            details=details
        )

# =============================================================================
# ERROR RESPONSE MODELS
# =============================================================================

class ErrorDetail(BaseModel):
    """Detailed error information"""
    error_code: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    request_id: Optional[str] = None

class ValidationErrorDetail(BaseModel):
    """Validation error detail"""
    field: str
    message: str
    type: str
    input_value: Any = None

class ValidationErrorResponse(BaseModel):
    """Validation error response"""
    error: str = "Validation Error"
    message: str = "The request contains invalid data"
    details: List[ValidationErrorDetail]
    total_errors: int
    timestamp: datetime = Field(default_factory=datetime.now)
    request_id: Optional[str] = None

# =============================================================================
# GLOBAL EXCEPTION HANDLERS
# =============================================================================

@app.exception_handler(APIError)
async def api_error_handler(request: Request, exc: APIError):
    """
    Handle custom API errors
    """
    request_id = str(uuid.uuid4())
    
    # Log the error
    logger.error(f"API Error [{request_id}]: {exc.error_code} - {exc.message}", 
                extra={"details": exc.details, "path": request.url.path})
    
    status_code_map = {
        "USER_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "ITEM_NOT_FOUND": status.HTTP_404_NOT_FOUND,
        "USER_INACTIVE": status.HTTP_403_FORBIDDEN,
        "PERMISSION_DENIED": status.HTTP_403_FORBIDDEN,
        "BUSINESS_LOGIC_ERROR": status.HTTP_400_BAD_REQUEST,
    }
    
    status_code = status_code_map.get(exc.error_code, status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    error_response = ErrorDetail(
        error_code=exc.error_code,
        message=exc.message,
        details=exc.details,
        request_id=request_id
    )
    
    return JSONResponse(
        status_code=status_code,
        content=error_response.dict()
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Handle request validation errors with detailed information
    """
    request_id = str(uuid.uuid4())
    
    # Log validation error
    logger.warning(f"Validation Error [{request_id}]: {len(exc.errors())} errors on {request.url.path}")
    
    error_details = []
    for error in exc.errors():
        field_path = " -> ".join(str(loc) for loc in error["loc"])
        error_detail = ValidationErrorDetail(
            field=field_path,
            message=error["msg"],
            type=error["type"],
            input_value=error.get("input")
        )
        error_details.append(error_detail)
    
    error_response = ValidationErrorResponse(
        details=error_details,
        total_errors=len(error_details),
        request_id=request_id
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.dict()
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Handle unexpected exceptions
    """
    request_id = str(uuid.uuid4())
    
    # Log the full traceback
    logger.error(f"Unexpected Error [{request_id}]: {str(exc)}", 
                extra={"traceback": traceback.format_exc(), "path": request.url.path})
    
    error_response = ErrorDetail(
        error_code="INTERNAL_SERVER_ERROR",
        message="An unexpected error occurred. Please try again later.",
        details={"request_id": request_id},
        request_id=request_id
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.dict()
    )

# =============================================================================
# HELPER FUNCTIONS FOR ERROR HANDLING
# =============================================================================

def get_user_or_raise(user_id: int):
    """Get user by ID or raise appropriate error"""
    if user_id not in users_db:
        raise UserNotFoundError(user_id)
    
    user = users_db[user_id]
    if not user["active"]:
        raise UserInactiveError(user_id, user["username"])
    
    return user

def get_item_or_raise(item_id: int):
    """Get item by ID or raise appropriate error"""
    if item_id not in items_db:
        raise ItemNotFoundError(item_id)
    return items_db[item_id]

def check_item_permission(user_id: int, item_id: int, action: str):
    """Check if user has permission to perform action on item"""
    user = get_user_or_raise(user_id)
    item = get_item_or_raise(item_id)
    
    if item["owner_id"] != user_id:
        raise PermissionDeniedError(action, f"item:{item_id}", user_id)
    
    return item

# =============================================================================
# BASIC ERROR EXAMPLES
# =============================================================================

@app.get("/users/{user_id}", tags=["basic-errors"])
def get_user(user_id: int):
    """
    Get user by ID - demonstrates custom error handling
    """
    user = get_user_or_raise(user_id)
    return {"user": user}

@app.get("/items/{item_id}", tags=["basic-errors"])
def get_item(item_id: int):
    """
    Get item by ID - demonstrates item not found error
    """
    item = get_item_or_raise(item_id)
    return {"item": item}

@app.delete("/items/{item_id}", tags=["basic-errors"])
def delete_item(item_id: int, user_id: int):
    """
    Delete item - demonstrates permission checking
    """
    item = check_item_permission(user_id, item_id, "delete")
    del items_db[item_id]
    return {"message": f"Item {item_id} deleted successfully"}

# =============================================================================
# BUSINESS LOGIC ERRORS
# =============================================================================

class TransferRequest(BaseModel):
    from_user_id: int
    to_user_id: int
    item_id: int
    reason: Optional[str] = None

@app.post("/items/transfer", tags=["business-errors"])
def transfer_item(transfer: TransferRequest):
    """
    Transfer item between users - demonstrates business logic validation
    """
    # Validate users exist and are active
    from_user = get_user_or_raise(transfer.from_user_id)
    to_user = get_user_or_raise(transfer.to_user_id)
    
    # Check if transferring to self
    if transfer.from_user_id == transfer.to_user_id:
        raise BusinessLogicError(
            "Cannot transfer item to yourself",
            {"from_user_id": transfer.from_user_id, "to_user_id": transfer.to_user_id}
        )
    
    # Check item ownership
    item = check_item_permission(transfer.from_user_id, transfer.item_id, "transfer")
    
    # Business rule: expensive items (>$500) require reason
    if item["price"] > 500 and not transfer.reason:
        raise BusinessLogicError(
            "Transfer reason is required for items worth more than $500",
            {"item_price": item["price"], "required_reason": True}
        )
    
    # Perform transfer
    items_db[transfer.item_id]["owner_id"] = transfer.to_user_id
    
    return {
        "message": "Item transferred successfully",
        "from_user": from_user["username"],
        "to_user": to_user["username"],
        "item": item["name"],
        "reason": transfer.reason
    }

# =============================================================================
# HTTP EXCEPTION EXAMPLES
# =============================================================================

@app.get("/admin/users", tags=["http-exceptions"])
def get_admin_users(admin_token: Optional[str] = None):
    """
    Admin endpoint - demonstrates different HTTP exceptions
    """
    # Check for admin token
    if not admin_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin token is required",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    # Validate admin token (simplified)
    if admin_token != "admin_secret_token":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid admin token"
        )
    
    # Return admin data
    return {
        "users": list(users_db.values()),
        "total": len(users_db),
        "admin_access": True
    }

@app.post("/items/{item_id}/archive", tags=["http-exceptions"])
def archive_item(item_id: int, force: bool = False):
    """
    Archive item - demonstrates conditional errors
    """
    if item_id not in items_db:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "error": "Item not found",
                "item_id": item_id,
                "available_items": list(items_db.keys())
            }
        )
    
    item = items_db[item_id]
    
    # Business rule: expensive items require force flag
    if item["price"] > 100 and not force:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "error": "Cannot archive expensive item without force flag",
                "item_price": item["price"],
                "force_required": True,
                "suggestion": "Add ?force=true to override this protection"
            }
        )
    
    # Archive the item (in real app, this would update status)
    return {
        "message": f"Item '{item['name']}' archived successfully",
        "item_id": item_id,
        "forced": force
    }

# =============================================================================
# VALIDATION WITH CUSTOM ERRORS
# =============================================================================

class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    price: float = Field(..., gt=0, le=10000)
    description: Optional[str] = Field(None, max_length=1000)
    category: str = Field(..., regex="^[a-zA-Z0-9_-]+$")

@app.post("/items/", tags=["validation-errors"])
def create_item(item: ItemCreate, owner_id: int):
    """
    Create item with validation and business logic errors
    """
    # Check if owner exists and is active
    owner = get_user_or_raise(owner_id)
    
    # Business rule: user can't have more than 10 items
    user_items = [item for item in items_db.values() if item["owner_id"] == owner_id]
    if len(user_items) >= 10:
        raise BusinessLogicError(
            "User cannot own more than 10 items",
            {"current_items": len(user_items), "limit": 10, "owner_id": owner_id}
        )
    
    # Business rule: duplicate names not allowed for same user
    duplicate_names = [i for i in user_items if i["name"].lower() == item.name.lower()]
    if duplicate_names:
        raise BusinessLogicError(
            "Item name already exists for this user",
            {"name": item.name, "owner_id": owner_id, "existing_item_id": duplicate_names[0]["id"]}
        )
    
    # Create item
    new_id = max(items_db.keys()) + 1 if items_db else 1
    new_item = {
        "id": new_id,
        "name": item.name,
        "price": item.price,
        "description": item.description,
        "category": item.category,
        "owner_id": owner_id
    }
    
    items_db[new_id] = new_item
    
    return {"message": "Item created successfully", "item": new_item}

# =============================================================================
# ERROR AGGREGATION
# =============================================================================

class BulkItemCreate(BaseModel):
    items: List[ItemCreate] = Field(..., min_items=1, max_items=10)
    owner_id: int

@app.post("/items/bulk", tags=["error-aggregation"])
def create_bulk_items(bulk_request: BulkItemCreate):
    """
    Create multiple items - demonstrates error aggregation
    """
    owner = get_user_or_raise(bulk_request.owner_id)
    
    # Collect all validation and business logic errors
    errors = []
    successful_items = []
    
    for index, item in enumerate(bulk_request.items):
        try:
            # Check user item limit
            current_items = len([i for i in items_db.values() if i["owner_id"] == bulk_request.owner_id])
            current_items += len(successful_items)  # Include items created in this batch
            
            if current_items >= 10:
                errors.append({
                    "index": index,
                    "item_name": item.name,
                    "error": "User item limit exceeded",
                    "details": {"current_count": current_items, "limit": 10}
                })
                continue
            
            # Check for duplicate names
            all_names = [i["name"].lower() for i in items_db.values() if i["owner_id"] == bulk_request.owner_id]
            all_names.extend([i["name"].lower() for i in successful_items])
            
            if item.name.lower() in all_names:
                errors.append({
                    "index": index,
                    "item_name": item.name,
                    "error": "Duplicate item name",
                    "details": {"name": item.name}
                })
                continue
            
            # Create item
            new_id = max(items_db.keys()) + 1 if items_db else 1
            new_id += len(successful_items)  # Ensure unique IDs
            
            new_item = {
                "id": new_id,
                "name": item.name,
                "price": item.price,
                "description": item.description,
                "category": item.category,
                "owner_id": bulk_request.owner_id
            }
            
            successful_items.append(new_item)
            
        except Exception as e:
            errors.append({
                "index": index,
                "item_name": item.name,
                "error": str(e),
                "details": {"type": type(e).__name__}
            })
    
    # Store successful items
    for item in successful_items:
        items_db[item["id"]] = item
    
    # Return results with any errors
    response = {
        "successful_items": successful_items,
        "successful_count": len(successful_items),
        "errors": errors,
        "error_count": len(errors),
        "total_processed": len(bulk_request.items)
    }
    
    # Return appropriate status code
    if len(errors) == 0:
        return response
    elif len(successful_items) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=response
        )
    else:
        # Partial success
        return JSONResponse(
            status_code=status.HTTP_207_MULTI_STATUS,
            content=response
        )

# =============================================================================
# HEALTH CHECK WITH ERROR SIMULATION
# =============================================================================

@app.get("/health", tags=["health"])
def health_check(simulate_error: Optional[str] = None):
    """
    Health check endpoint with error simulation for testing
    """
    if simulate_error == "500":
        raise Exception("Simulated internal server error")
    elif simulate_error == "timeout":
        import time
        time.sleep(10)  # Simulate timeout
    elif simulate_error == "validation":
        raise ValueError("Simulated validation error")
    elif simulate_error == "business":
        raise BusinessLogicError("Simulated business logic error")
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "database_items": len(items_db),
        "database_users": len(users_db)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

"""
Error Handling Features Demonstrated:

1. **Custom Exception Classes**:
   - Structured error hierarchy
   - Domain-specific exceptions
   - Error codes and details

2. **Global Exception Handlers**:
   - Custom API error handler
   - Validation error handler
   - Unexpected error handler

3. **HTTP Exceptions**:
   - Proper status codes
   - Detailed error responses
   - Headers for authentication

4. **Business Logic Errors**:
   - Domain rule validation
   - Conditional error handling
   - Contextual error information

5. **Error Aggregation**:
   - Bulk operation errors
   - Partial success handling
   - Multi-status responses

6. **Error Logging**:
   - Request ID tracking
   - Structured logging
   - Error details capture

7. **Error Response Models**:
   - Consistent error format
   - Validation error details
   - Timestamp and tracking

Key Error Handling Principles:
- Use appropriate HTTP status codes
- Provide detailed, actionable error messages
- Log errors for debugging and monitoring
- Handle errors gracefully without exposing sensitive data
- Use consistent error response formats
- Implement proper validation and business logic checks

Test error scenarios:
- GET /users/999 (user not found)
- GET /users/2 (inactive user)
- DELETE /items/1?user_id=2 (permission denied)
- POST /items/transfer (business logic errors)
- GET /admin/users (authentication errors)
- POST /items/ (validation errors)
- POST /items/bulk (error aggregation)
- GET /health?simulate_error=500 (internal server error)
"""