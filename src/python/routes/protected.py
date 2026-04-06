"""Protected resource endpoints."""

from fastapi import APIRouter, HTTPException, status, Header, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from auth.jwt_handler import jwt_handler
from models.user import User, UserRepository
from database import get_db
from auth.rbac import rbac, Permission, Role
from typing import Optional


router = APIRouter(prefix="/protected", tags=["protected"])


class ProtectedResource(BaseModel):
    """Protected resource response."""
    message: str
    user_id: str
    data: Optional[dict] = None
    permissions: Optional[list] = None


class SecureDataResponse(BaseModel):
    """Secure data response with RBAC information."""
    user_id: str
    username: str
    role: Optional[str] = None
    permissions: list
    secure_data: str


async def get_current_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """
    Extract and validate current user from JWT token via Authorization header.
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid token"
        )
    
    # Extract token without "Bearer " prefix
    token = authorization[7:]
    
    # Verify token
    payload = jwt_handler.verify_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    user_id = payload.get("sub")
    user_repo = UserRepository(db)
    user = user_repo.get_by_id(user_id)
    
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive"
        )
    
    return user


@router.get("/admin", response_model=ProtectedResource)
async def admin_only(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """
    Admin-only protected resource.

    Demonstrates role-based access control.
    """
    user = await get_current_user(authorization, db)
    
    # Check if user has admin role
    try:
        rbac.require_role(user.user_id, Role.ADMIN)
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    return ProtectedResource(
        message="This is an admin-only resource",
        user_id=user.user_id,
        data={"admin_data": "sensitive information"}
    )


@router.get("/data", response_model=dict)
async def user_data(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """
    User-accessible protected resource.

    Requires READ_DATA permission.
    """
    user = await get_current_user(authorization, db)
    
    # Check if user has read data permission
    try:
        rbac.require_permission(user.user_id, Permission.READ_DATA)
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    # Get user RBAC information
    user_rbac = rbac.get_user(user.user_id)
    permissions = []
    if user_rbac:
        permissions = [str(p) for p in user_rbac.get_permissions()]
    
    return {
        "message": "This is protected user data",
        "user_id": user.user_id,
        "permissions": permissions,
        "data": {"user_data": "accessible to authenticated users"}
    }


@router.get("/secure-data", response_model=SecureDataResponse)
async def secure_data(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)):
    """
    Secure data endpoint with fine-grained access control.
    """
    user = await get_current_user(authorization, db)
    
    # Check multiple permissions
    user_rbac = rbac.get_user(user.user_id)
    if not user_rbac or not user_rbac.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user"
        )
    
    permissions = user_rbac.get_permissions()
    user_role = list(user_rbac.roles)[0] if user_rbac.roles else None
    
    return SecureDataResponse(
        user_id=user.user_id,
        username=user.username,
        role=str(user_role) if user_role else None,
        permissions=[str(p) for p in permissions],
        secure_data="Only accessible to authenticated users"
    )
