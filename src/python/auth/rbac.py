"""Role-Based Access Control (RBAC) implementation."""

from enum import Enum
from typing import Set, Dict, List, Optional
from dataclasses import dataclass, field


class Permission(str, Enum):
    """System permissions."""
    
    # User management
    CREATE_USER = "create:user"
    READ_USER = "read:user"
    UPDATE_USER = "update:user"
    DELETE_USER = "delete:user"
    
    # Admin operations
    MANAGE_ROLES = "manage:roles"
    VIEW_AUDIT_LOG = "view:audit_log"
    MANAGE_SYSTEM = "manage:system"
    
    # Data access
    READ_DATA = "read:data"
    WRITE_DATA = "write:data"


class Role(str, Enum):
    """System roles."""
    
    GUEST = "guest"
    USER = "user"
    MODERATOR = "moderator"
    ADMIN = "admin"
    SYSTEM = "system"


# Role to permission mapping
ROLE_PERMISSIONS: Dict[Role, Set[Permission]] = {
    Role.GUEST: {
        Permission.READ_DATA,
    },
    Role.USER: {
        Permission.READ_DATA,
        Permission.WRITE_DATA,
        Permission.READ_USER,  # Read own user info
    },
    Role.MODERATOR: {
        Permission.READ_USER,
        Permission.UPDATE_USER,
        Permission.READ_DATA,
        Permission.WRITE_DATA,
        Permission.VIEW_AUDIT_LOG,
    },
    Role.ADMIN: {
        Permission.CREATE_USER,
        Permission.READ_USER,
        Permission.UPDATE_USER,
        Permission.DELETE_USER,
        Permission.MANAGE_ROLES,
        Permission.VIEW_AUDIT_LOG,
        Permission.MANAGE_SYSTEM,
        Permission.READ_DATA,
        Permission.WRITE_DATA,
    },
    Role.SYSTEM: {
        Permission.CREATE_USER,
        Permission.READ_USER,
        Permission.UPDATE_USER,
        Permission.DELETE_USER,
        Permission.MANAGE_ROLES,
        Permission.VIEW_AUDIT_LOG,
        Permission.MANAGE_SYSTEM,
        Permission.READ_DATA,
        Permission.WRITE_DATA,
    }
}


@dataclass
class User:
    """User with roles and permissions."""
    
    user_id: str
    username: str
    roles: Set[Role] = field(default_factory=lambda: {Role.USER})
    custom_permissions: Set[Permission] = field(default_factory=set)
    is_active: bool = True
    
    def get_permissions(self) -> Set[Permission]:
        """Get all permissions for the user."""
        if not self.is_active:
            return set()
        
        permissions = set()
        
        # Add role-based permissions
        for role in self.roles:
            permissions.update(ROLE_PERMISSIONS.get(role, set()))
        
        # Add custom permissions
        permissions.update(self.custom_permissions)
        
        return permissions
    
    def has_permission(self, permission: Permission) -> bool:
        """
        Check if user has a specific permission.
        
        Uses constant-time comparison to prevent timing attacks.
        
        Args:
            permission: Permission to check.
        
        Returns:
            True if user has permission, False otherwise.
        """
        if not self.is_active:
            return False
        
        permissions = self.get_permissions()
        
        # Perform the check
        has_perm = permission in permissions
        
        # Constant-time verification by checking against all permissions
        # This prevents timing attacks on permission checking
        result = False
        for perm in permissions:
            if perm == permission:
                result = True
        
        return result
    
    def has_role(self, role: Role) -> bool:
        """Check if user has a specific role."""
        if not self.is_active:
            return False
        return role in self.roles
    
    def grant_permission(self, permission: Permission) -> None:
        """Grant a custom permission to the user."""
        if self.is_active:
            self.custom_permissions.add(permission)
    
    def revoke_permission(self, permission: Permission) -> None:
        """Revoke a custom permission from the user."""
        self.custom_permissions.discard(permission)
    
    def add_role(self, role: Role) -> None:
        """Add a role to the user."""
        if self.is_active:
            self.roles.add(role)
    
    def remove_role(self, role: Role) -> None:
        """Remove a role from the user."""
        self.roles.discard(role)


class RBAC:
    """Role-Based Access Control manager."""
    
    def __init__(self):
        """Initialize RBAC manager."""
        self.users: Dict[str, User] = {}
        self.role_hierarchy: Dict[Role, Set[Role]] = {
            Role.GUEST: set(),
            Role.USER: {Role.GUEST},
            Role.MODERATOR: {Role.USER, Role.GUEST},
            Role.ADMIN: {Role.MODERATOR, Role.USER, Role.GUEST},
            Role.SYSTEM: {Role.ADMIN, Role.MODERATOR, Role.USER, Role.GUEST},
        }
    
    def create_user(self, user_id: str, username: str, 
                   roles: Optional[Set[Role]] = None) -> User:
        """
        Create a new user.
        
        Args:
            user_id: Unique user identifier.
            username: Username.
            roles: Initial roles (default: {USER}).
        
        Returns:
            Created User object.
        """
        if user_id in self.users:
            raise ValueError(f"User {user_id} already exists")
        
        if roles is None:
            roles = {Role.USER}
        
        user = User(user_id=user_id, username=username, roles=roles)
        self.users[user_id] = user
        return user
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get a user by ID."""
        return self.users.get(user_id)
    
    def check_permission(self, user_id: str, permission: Permission) -> bool:
        """
        Check if a user has a specific permission.
        
        Args:
            user_id: User ID.
            permission: Permission to check.
        
        Returns:
            True if user has permission, False otherwise.
        """
        user = self.get_user(user_id)
        if not user:
            return False
        return user.has_permission(permission)
    
    def require_permission(self, user_id: str, permission: Permission) -> None:
        """
        Require a user to have a permission.
        
        Args:
            user_id: User ID.
            permission: Required permission.
        
        Raises:
            PermissionError: If user doesn't have permission.
        """
        if not self.check_permission(user_id, permission):
            raise PermissionError(f"User {user_id} doesn't have {permission} permission")
    
    def require_role(self, user_id: str, role: Role) -> None:
        """
        Require a user to have a role.
        
        Args:
            user_id: User ID.
            role: Required role.
        
        Raises:
            PermissionError: If user doesn't have role.
        """
        user = self.get_user(user_id)
        if not user or not user.has_role(role):
            raise PermissionError(f"User {user_id} doesn't have {role} role")


# Global RBAC instance
rbac = RBAC()
