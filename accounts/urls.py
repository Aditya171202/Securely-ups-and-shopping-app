# accounts/urls.py
from django.urls import path
from . import views
from django.views.generic import RedirectView

urlpatterns = [
    path('', views.login_user, name='accounts_home'),

    path('register/', views.register_user, name='register'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
]

