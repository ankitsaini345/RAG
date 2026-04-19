"""
Authentication and authorization for API.
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer
import hashlib
from app.core.config import settings
from app.core.models import User, UserRole
from app.core.logger import logger
from app.core.exceptions import AuthenticationError, AuthorizationError


# Setup HTTP Bearer for Swagger UI
http_bearer = HTTPBearer()


def create_access_token(user_id: str, role: UserRole, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create JWT token.
    
    Args:
        user_id: User ID
        role: User role
        expires_delta: Token expiration time
        
    Returns:
        JWT token
    """
    if expires_delta is None:
        expires_delta = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    expire = datetime.utcnow() + expires_delta
    to_encode = {
        "user_id": user_id,
        "role": role.value,
        "exp": expire
    }
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM
    )
    
    return encoded_jwt


def verify_token(token: str) -> dict:
    """
    Verify JWT token.
    
    Args:
        token: JWT token to verify
        
    Returns:
        Token payload
        
    Raises:
        AuthenticationError: If token is invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )
        return payload
    except JWTError as e:
        logger.error(f"Token verification failed: {str(e)}")
        raise AuthenticationError("Invalid or expired token")


async def get_current_user(credentials = Depends(http_bearer)) -> User:
    """
    Get current authenticated user.
    
    Args:
        credentials: HTTP bearer credentials from request
        
    Returns:
        User object
        
    Raises:
        AuthenticationError: If authentication fails
    """
    try:
        token = credentials.credentials
        payload = verify_token(token)
        
        user_id = payload.get("user_id")
        role = payload.get("role")
        
        if user_id is None:
            raise AuthenticationError("Invalid token payload")
        
        user = User(
            user_id=user_id,
            username=user_id,
            email=f"{user_id}@example.com",
            role=UserRole(role) if role else UserRole.USER
        )
        
        return user
    except AuthenticationError:
        raise
    except Exception as e:
        logger.error(f"Authentication failed: {str(e)}")
        raise AuthenticationError("Authentication failed")


def require_role(*allowed_roles: UserRole):
    """
    Dependency to require specific roles.
    
    Args:
        allowed_roles: Roles that are allowed
        
    Returns:
        Dependency function
    """
    async def check_role(user: User = Depends(get_current_user)) -> User:
        if user.role not in allowed_roles:
            logger.warning(f"Authorization failed: User {user.user_id} with role {user.role} not in {allowed_roles}")
            raise AuthorizationError(
                f"User role {user.role} not authorized for this operation"
            )
        return user
    
    return check_role


class DemoUsers:
    """Demo users for testing."""
    
    DEMO_USERS = {
        "admin123": {
            "password_hash": hashlib.sha256("admin_password".encode()).hexdigest(),
            "role": UserRole.ADMIN,
            "username": "admin"
        },
        "user123": {
            "password_hash": hashlib.sha256("user_password".encode()).hexdigest(),
            "role": UserRole.USER,
            "username": "user"
        },
        "viewer123": {
            "password_hash": hashlib.sha256("viewer_password".encode()).hexdigest(),
            "role": UserRole.VIEWER,
            "username": "viewer"
        }
    }
    
    @classmethod
    def authenticate(cls, username: str, password: str) -> Optional[tuple]:
        """
        Authenticate user.
        
        Args:
            username: Username
            password: Password
            
        Returns:
            Tuple of (user_id, role) if authentication succeeds, None otherwise
        """
        for user_id, user_data in cls.DEMO_USERS.items():
            password_hash = hashlib.sha256(password.encode()).hexdigest()
            if (user_data["username"] == username and 
                user_data["password_hash"] == password_hash):
                return user_id, user_data["role"]
        
        return None
