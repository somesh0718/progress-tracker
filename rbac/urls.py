from django.urls import path
from . import views

urlpatterns = [
    # Authentication endpoints
    path('auth/login/', views.AuthenticationView.as_view(), name='login'),
    path('auth/logout/', views.LogoutView.as_view(), name='logout'),
    
    # User management endpoints
    path('users/', views.UserView.as_view(), name='users_list'),
    path('users/<str:user_id>/', views.UserView.as_view(), name='user_detail'),
    
    # Profile management
    path('profile/', views.ProfileView.as_view(), name='profile'),
    
    # Role and permission endpoints
    path('roles/', views.RoleView.as_view(), name='roles_list'),
    path('roles/<str:role_id>/', views.RoleView.as_view(), name='role_detail'),
    path('permissions/', views.PermissionView.as_view(), name='permissions_list'),
    
    # Protected endpoints for demonstration
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('reports/', views.reports_view, name='reports'),
    path('reports/create/', views.create_report_view, name='create_report'),
    path('admin/', views.admin_panel_view, name='admin_panel'),
    path('management/', views.management_view, name='management'),
]