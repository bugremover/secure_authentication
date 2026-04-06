"""RBAC and permission tests."""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src', 'python'))

import pytest
from auth.rbac import RBAC, User, Role, Permission


class TestUser:
    """Test User model."""
    
    def test_user_creation(self):
        """Test creating a user."""
        user = User("user1", "john_doe", roles={Role.USER})
        assert user.user_id == "user1"
        assert user.username == "john_doe"
        assert Role.USER in user.roles
    
    def test_user_permissions(self):
        """Test getting user permissions."""
        user = User("user1", "john_doe", roles={Role.USER})
        permissions = user.get_permissions()
        
        assert Permission.READ_DATA in permissions
        assert Permission.READ_USER in permissions
    
    def test_user_permission_check(self):
        """Test checking specific permission."""
        user = User("user1", "john_doe", roles={Role.USER})
        
        assert user.has_permission(Permission.READ_DATA)
        assert user.has_permission(Permission.READ_USER)
        assert not user.has_permission(Permission.MANAGE_ROLES)
    
    def test_user_inactive(self):
        """Test inactive user has no permissions."""
        user = User("user1", "john_doe", roles={Role.ADMIN}, is_active=False)
        
        assert not user.has_permission(Permission.MANAGE_SYSTEM)
        assert user.get_permissions() == set()
    
    def test_admin_permissions(self):
        """Test admin has all permissions."""
        user = User("user1", "admin", roles={Role.ADMIN})
        permissions = user.get_permissions()
        
        assert Permission.CREATE_USER in permissions
        assert Permission.DELETE_USER in permissions
        assert Permission.MANAGE_ROLES in permissions
        assert Permission.MANAGE_SYSTEM in permissions
    
    def test_custom_permissions(self):
        """Test granting custom permissions."""
        user = User("user1", "john_doe", roles={Role.USER})
        
        # Grant custom permission
        user.grant_permission(Permission.MANAGE_ROLES)
        assert user.has_permission(Permission.MANAGE_ROLES)
        
        # Revoke custom permission
        user.revoke_permission(Permission.MANAGE_ROLES)
        assert not user.has_permission(Permission.MANAGE_ROLES)


class TestRBAC:
    """Test RBAC system."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.rbac = RBAC()
    
    def test_create_user(self):
        """Test creating user in RBAC."""
        user = self.rbac.create_user("user1", "john_doe")
        
        assert user.user_id == "user1"
        assert user.username == "john_doe"
    
    def test_get_user(self):
        """Test retrieving user."""
        self.rbac.create_user("user1", "john_doe")
        user = self.rbac.get_user("user1")
        
        assert user is not None
        assert user.username == "john_doe"
    
    def test_duplicate_user_creation(self):
        """Test creating duplicate user raises error."""
        self.rbac.create_user("user1", "john_doe")
        
        with pytest.raises(ValueError):
            self.rbac.create_user("user1", "jane_doe")
    
    def test_permission_check(self):
        """Test checking user permission."""
        self.rbac.create_user("user1", "john_doe", roles={Role.USER})
        
        assert self.rbac.check_permission("user1", Permission.READ_DATA)
        assert not self.rbac.check_permission("user1", Permission.MANAGE_SYSTEM)
    
    def test_require_permission(self):
        """Test requiring permission."""
        self.rbac.create_user("user1", "john_doe", roles={Role.USER})
        
        # Should succeed
        self.rbac.require_permission("user1", Permission.READ_DATA)
        
        # Should raise
        with pytest.raises(PermissionError):
            self.rbac.require_permission("user1", Permission.MANAGE_SYSTEM)
    
    def test_require_role(self):
        """Test requiring role."""
        self.rbac.create_user("user1", "john_doe", roles={Role.USER})
        
        # Should succeed
        self.rbac.require_role("user1", Role.USER)
        
        # Should raise
        with pytest.raises(PermissionError):
            self.rbac.require_role("user1", Role.ADMIN)
    
    def test_role_hierarchy(self):
        """Test role hierarchy."""
        admin_user = self.rbac.create_user("admin1", "admin", roles={Role.ADMIN})
        guest_user = self.rbac.create_user("guest1", "guest", roles={Role.GUEST})
        
        # Admin permissions should include guest permissions
        admin_perms = admin_user.get_permissions()
        guest_perms = guest_user.get_permissions()
        
        assert guest_perms.issubset(admin_perms)


class TestAccessControl:
    """Test access control scenarios."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.rbac = RBAC()
    
    def test_guest_access(self):
        """Test guest user access."""
        guest = self.rbac.create_user("guest1", "guest", roles={Role.GUEST})
        
        assert guest.has_permission(Permission.READ_DATA)
        assert not guest.has_permission(Permission.WRITE_DATA)
    
    def test_user_access(self):
        """Test regular user access."""
        user = self.rbac.create_user("user1", "john", roles={Role.USER})
        
        assert user.has_permission(Permission.READ_DATA)
        assert user.has_permission(Permission.WRITE_DATA)
        assert not user.has_permission(Permission.DELETE_USER)
    
    def test_moderator_access(self):
        """Test moderator access."""
        mod = self.rbac.create_user("mod1", "moderator", roles={Role.MODERATOR})
        
        assert mod.has_permission(Permission.UPDATE_USER)
        assert mod.has_permission(Permission.VIEW_AUDIT_LOG)
        assert not mod.has_permission(Permission.DELETE_USER)
    
    def test_admin_access(self):
        """Test admin access."""
        admin = self.rbac.create_user("admin1", "admin", roles={Role.ADMIN})
        
        # Admin should have all permissions
        assert admin.has_permission(Permission.CREATE_USER)
        assert admin.has_permission(Permission.DELETE_USER)
        assert admin.has_permission(Permission.MANAGE_ROLES)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
