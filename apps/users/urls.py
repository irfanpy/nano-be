from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    LoginView, RegisterView, LogoutView, MeView,
    ChangePasswordView, ForgotPasswordView, ResetPasswordView,
)

urlpatterns = [
    path('login/',           LoginView.as_view(),           name='auth-login'),
    path('register/',        RegisterView.as_view(),        name='auth-register'),
    path('logout/',          LogoutView.as_view(),          name='auth-logout'),
    path('token/refresh/',   TokenRefreshView.as_view(),    name='token-refresh'),
    path('me/',              MeView.as_view(),              name='auth-me'),
    path('change-password/', ChangePasswordView.as_view(),  name='change-password'),
    path('forgot-password/', ForgotPasswordView.as_view(),  name='forgot-password'),
    path('reset-password/',  ResetPasswordView.as_view(),   name='reset-password'),
]
