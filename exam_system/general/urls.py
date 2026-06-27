from django.urls import path
from . import views

app_name = 'general'

urlpatterns = [
    path('', views.home, name='home'),
    path('profile_redirect/', views.profile_redirect, name='profile_redirect'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),  # custom login view
    path('logout/', views.logout_view, name='logout'),

    # Add admin login path (make sure view name matches exactly)
    path('admin/login/', views.appadmin_login, name='appadmin_login'),
]
