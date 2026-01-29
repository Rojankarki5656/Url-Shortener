from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('create/', views.create_short_url, name='create'),
    path('delete/<int:pk>/', views.delete_url, name='delete'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('qr/<str:short_key>/', views.qr_code),
    path('<str:short_key>/', views.redirect_url),
]
