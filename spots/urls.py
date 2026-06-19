from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
urlpatterns = [
    path('', views.home_feed, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='spots/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    
    # Add this line:
    path('add-spot/', views.add_spot, name='add_spot'),
    # NEW: The dynamic detail route using the spot's database ID
    path('spot/<int:spot_id>/', views.spot_detail, name='spot_detail'),
    path('spot/<int:spot_id>/comment/', views.add_comment, name='add_comment'),
    path('spot/<int:spot_id>/like/', views.toggle_like, name='toggle_like'),
    path('user/<str:username>/', views.user_profile, name='user_profile'),
    path('user/<str:username>/follow/', views.toggle_follow, name='toggle_follow'),
]