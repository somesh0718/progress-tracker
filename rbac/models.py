import json
import hashlib
import uuid
from datetime import datetime, timezone
from pathlib import Path
from django.conf import settings


class JSONDataManager:
    """Base class for managing JSON data files"""
    
    def __init__(self, filename):
        self.data_dir = getattr(settings, 'JSON_DATA_DIR', Path(__file__).parent.parent / 'data')
        self.filepath = self.data_dir / filename
        self._data = None
    
    def load_data(self):
        """Load data from JSON file"""
        if self._data is None:
            try:
                with open(self.filepath, 'r') as file:
                    self._data = json.load(file)
            except FileNotFoundError:
                self._data = {}
        return self._data
    
    def save_data(self):
        """Save data to JSON file"""
        with open(self.filepath, 'w') as file:
            json.dump(self._data, file, indent=2, default=str)
    
    def get(self, key):
        """Get item by key"""
        data = self.load_data()
        return data.get(key)
    
    def set(self, key, value):
        """Set item by key"""
        data = self.load_data()
        data[key] = value
        self._data = data
        self.save_data()
    
    def delete(self, key):
        """Delete item by key"""
        data = self.load_data()
        if key in data:
            del data[key]
            self._data = data
            self.save_data()
            return True
        return False
    
    def all(self):
        """Get all items"""
        return self.load_data()


class User:
    """User model that works with JSON storage"""
    
    data_manager = JSONDataManager('users.json')
    
    def __init__(self, id=None, username=None, password=None, email=None, 
                 roles=None, is_active=True, created_at=None, last_login=None):
        self.id = id or str(uuid.uuid4())
        self.username = username
        self.password = password  # In production, this should be hashed
        self.email = email
        self.roles = roles or []
        self.is_active = is_active
        self.created_at = created_at or datetime.now(timezone.utc).isoformat()
        self.last_login = last_login
    
    @classmethod
    def get(cls, user_id):
        """Get user by ID"""
        user_data = cls.data_manager.get(user_id)
        if user_data:
            return cls(**user_data)
        return None
    
    @classmethod
    def get_by_username(cls, username):
        """Get user by username"""
        all_users = cls.data_manager.all()
        for user_id, user_data in all_users.items():
            if user_data.get('username') == username:
                return cls(**user_data)
        return None
    
    @classmethod
    def authenticate(cls, username, password):
        """Authenticate user with username and password"""
        user = cls.get_by_username(username)
        if user and user.check_password(password) and user.is_active:
            user.last_login = datetime.now(timezone.utc).isoformat()
            user.save()
            return user
        return None
    
    @classmethod
    def all(cls):
        """Get all users"""
        users_data = cls.data_manager.all()
        return [cls(**user_data) for user_data in users_data.values()]
    
    def check_password(self, password):
        """Check if password is correct"""
        # In production, use proper password hashing
        return self.password == password
    
    def set_password(self, password):
        """Set password (should be hashed in production)"""
        # In production, hash the password
        self.password = password
    
    def has_role(self, role_name):
        """Check if user has a specific role"""
        return role_name in self.roles
    
    def has_permission(self, permission):
        """Check if user has a specific permission"""
        user_permissions = self.get_permissions()
        return permission in user_permissions or '*' in user_permissions
    
    def get_permissions(self):
        """Get all permissions for user based on roles"""
        permissions = set()
        role_manager = Role.data_manager
        
        for role_name in self.roles:
            role_data = role_manager.get(role_name)
            if role_data:
                role_permissions = role_data.get('permissions', [])
                permissions.update(role_permissions)
        
        return list(permissions)
    
    def save(self):
        """Save user to JSON storage"""
        user_data = {
            'id': self.id,
            'username': self.username,
            'password': self.password,
            'email': self.email,
            'roles': self.roles,
            'is_active': self.is_active,
            'created_at': self.created_at,
            'last_login': self.last_login
        }
        self.data_manager.set(self.id, user_data)
    
    def delete(self):
        """Delete user from JSON storage"""
        return self.data_manager.delete(self.id)
    
    def to_dict(self, include_password=False):
        """Convert user to dictionary"""
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'roles': self.roles,
            'is_active': self.is_active,
            'created_at': self.created_at,
            'last_login': self.last_login,
            'permissions': self.get_permissions()
        }
        if include_password:
            data['password'] = self.password
        return data


class Role:
    """Role model that works with JSON storage"""
    
    data_manager = JSONDataManager('roles.json')
    
    def __init__(self, id=None, name=None, description=None, permissions=None):
        self.id = id
        self.name = name
        self.description = description
        self.permissions = permissions or []
    
    @classmethod
    def get(cls, role_id):
        """Get role by ID"""
        role_data = cls.data_manager.get(role_id)
        if role_data:
            return cls(**role_data)
        return None
    
    @classmethod
    def all(cls):
        """Get all roles"""
        roles_data = cls.data_manager.all()
        return [cls(**role_data) for role_data in roles_data.values()]
    
    def save(self):
        """Save role to JSON storage"""
        role_data = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'permissions': self.permissions
        }
        self.data_manager.set(self.id, role_data)
    
    def delete(self):
        """Delete role from JSON storage"""
        return self.data_manager.delete(self.id)
    
    def to_dict(self):
        """Convert role to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'permissions': self.permissions
        }


class Permission:
    """Permission model that works with JSON storage"""
    
    data_manager = JSONDataManager('permissions.json')
    
    def __init__(self, id=None, name=None, description=None, resource=None, action=None):
        self.id = id
        self.name = name
        self.description = description
        self.resource = resource
        self.action = action
    
    @classmethod
    def get(cls, permission_id):
        """Get permission by ID"""
        permission_data = cls.data_manager.get(permission_id)
        if permission_data:
            return cls(**permission_data)
        return None
    
    @classmethod
    def all(cls):
        """Get all permissions"""
        permissions_data = cls.data_manager.all()
        return [cls(**permission_data) for permission_data in permissions_data.values()]
    
    def save(self):
        """Save permission to JSON storage"""
        permission_data = {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'resource': self.resource,
            'action': self.action
        }
        self.data_manager.set(self.id, permission_data)
    
    def delete(self):
        """Delete permission from JSON storage"""
        return self.data_manager.delete(self.id)
    
    def to_dict(self):
        """Convert permission to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'resource': self.resource,
            'action': self.action
        }


class Session:
    """Session model for managing user sessions"""
    
    data_manager = JSONDataManager('sessions.json')
    
    def __init__(self, token=None, user_id=None, created_at=None, expires_at=None):
        self.token = token or str(uuid.uuid4())
        self.user_id = user_id
        self.created_at = created_at or datetime.now(timezone.utc).isoformat()
        self.expires_at = expires_at
    
    @classmethod
    def get(cls, token):
        """Get session by token"""
        session_data = cls.data_manager.get(token)
        if session_data:
            return cls(**session_data)
        return None
    
    @classmethod
    def create_for_user(cls, user_id, expires_in_hours=24):
        """Create a new session for user"""
        from datetime import timedelta
        expires_at = datetime.now(timezone.utc) + timedelta(hours=expires_in_hours)
        
        session = cls(
            user_id=user_id,
            expires_at=expires_at.isoformat()
        )
        session.save()
        return session
    
    def is_valid(self):
        """Check if session is still valid"""
        if self.expires_at:
            expires_at = datetime.fromisoformat(self.expires_at.replace('Z', '+00:00'))
            return datetime.now(timezone.utc) < expires_at
        return True
    
    def get_user(self):
        """Get user associated with this session"""
        return User.get(self.user_id)
    
    def save(self):
        """Save session to JSON storage"""
        session_data = {
            'token': self.token,
            'user_id': self.user_id,
            'created_at': self.created_at,
            'expires_at': self.expires_at
        }
        self.data_manager.set(self.token, session_data)
    
    def delete(self):
        """Delete session from JSON storage"""
        return self.data_manager.delete(self.token)
