# Role-Based Access Control (RBAC) Django Backend

A Django-based Role-Based Access Control system that uses JSON files for data storage instead of a traditional database.

## Features

- **JWT-like token authentication** using JSON storage
- **Role-based access control** with flexible permission system
- **User management** with CRUD operations
- **Profile management** for users
- **No database dependency** - all data stored in JSON files
- **RESTful API** endpoints
- **Middleware support** for automatic authentication
- **Decorators** for easy permission checking

## Project Structure

```
rbac_backend/
├── data/                    # JSON data storage
│   ├── users.json          # User data
│   ├── roles.json          # Role definitions
│   ├── permissions.json    # Permission definitions
│   └── sessions.json       # Active sessions
├── rbac/                   # Django app
│   ├── models.py          # JSON-based models
│   ├── views.py           # API endpoints
│   ├── authentication.py  # Token authentication
│   ├── permissions.py     # Permission decorators
│   ├── middleware.py      # RBAC middleware
│   └── urls.py           # URL routing
└── rbac_backend/          # Django project settings
    ├── settings.py        # Configured for JSON storage
    └── urls.py           # Main URL configuration
```

## Default Users

The system comes with three pre-configured users:

| Username | Password   | Role    | Permissions |
|----------|------------|---------|-------------|
| admin    | admin123   | admin   | * (all)     |
| manager  | manager123 | manager | users:read/write, reports:read/write, dashboard:read |
| user     | user123    | user    | dashboard:read, profile:read/write |

## API Endpoints

### Authentication
- `POST /api/auth/login/` - Login and get token
- `POST /api/auth/logout/` - Logout and invalidate token

### User Management
- `GET /api/users/` - List all users (requires users:read)
- `POST /api/users/` - Create user (requires users:write)
- `GET /api/users/{id}/` - Get specific user (requires users:read)
- `PUT /api/users/{id}/` - Update user (requires users:write)
- `DELETE /api/users/{id}/` - Delete user (requires users:write)

### Profile Management
- `GET /api/profile/` - Get current user profile
- `PUT /api/profile/` - Update current user profile

### Roles & Permissions
- `GET /api/roles/` - List roles (admin only)
- `GET /api/roles/{id}/` - Get specific role (admin only)
- `GET /api/permissions/` - List permissions (admin only)

### Protected Endpoints (Examples)
- `GET /api/dashboard/` - Dashboard access (requires dashboard:read)
- `GET /api/reports/` - View reports (requires reports:read)
- `POST /api/reports/create/` - Create report (requires reports:write)
- `GET /api/admin/` - Admin panel (admin role only)
- `GET /api/management/` - Management interface (manager or admin role)

## Setup and Installation

1. **Install dependencies:**
   ```bash
   pip install django djangorestframework
   ```

2. **Run the development server:**
   ```bash
   python manage.py runserver
   ```

## API Usage Examples

### 1. Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'
```

Response:
```json
{
  "token": "12345-abcde-67890-fghij",
  "user": {
    "id": "admin",
    "username": "admin",
    "email": "admin@example.com",
    "roles": ["admin"],
    "permissions": ["*"]
  },
  "message": "Login successful"
}
```

### 2. Access Protected Endpoint
```bash
curl -X GET http://localhost:8000/api/dashboard/ \
  -H "Authorization: Bearer 12345-abcde-67890-fghij"
```

### 3. Create User (Admin Only)
```bash
curl -X POST http://localhost:8000/api/users/ \
  -H "Authorization: Bearer {admin_token}" \
  -H "Content-Type: application/json" \
  -d '{"username": "newuser", "password": "password123", "email": "newuser@example.com", "roles": ["user"]}'
```

### 4. Access Admin Panel
```bash
curl -X GET http://localhost:8000/api/admin/ \
  -H "Authorization: Bearer {admin_token}"
```

## Role System

### Roles
- **admin**: Full system access with all permissions (*)
- **manager**: Management access with specific permissions
- **user**: Basic user access with limited permissions

### Permissions
Permissions follow a `resource:action` pattern:
- `users:read` - View user information
- `users:write` - Create/update/delete users
- `reports:read` - View reports
- `reports:write` - Create/modify reports
- `dashboard:read` - Access dashboard
- `profile:read` - View own profile
- `profile:write` - Update own profile

## Security Features

1. **Token-based Authentication**: Secure session management with expiring tokens
2. **Role-based Authorization**: Fine-grained permission control
3. **Middleware Integration**: Automatic authentication on all requests
4. **Permission Decorators**: Easy protection of view functions
5. **Session Management**: Automatic cleanup of expired sessions

## Customization

### Adding New Roles
Edit `data/roles.json` to add new roles with specific permissions.

### Adding New Permissions
Edit `data/permissions.json` to define new permissions and update roles accordingly.

### Adding New Protected Endpoints
Use the provided decorators:
```python
@require_permission('custom:permission')
def my_protected_view(request):
    return JsonResponse({'message': 'Protected content'})
```

## Testing

The system includes comprehensive error handling and proper HTTP status codes:
- 200: Success
- 201: Created
- 400: Bad Request
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found

Test with different user roles to verify the RBAC functionality works as expected.

## Production Notes

For production deployment, consider:
1. **Password Hashing**: Implement proper password hashing (bcrypt, pbkdf2)
2. **Token Security**: Use cryptographically secure tokens
3. **HTTPS**: Always use HTTPS in production
4. **File Permissions**: Secure the JSON data files
5. **Backup**: Implement backup strategy for JSON data files
6. **Monitoring**: Add logging and monitoring for security events