from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path, reverse_lazy
from users.apps import UsersConfig
from users.views import UserCreateView, UserUpdateView, UserDetailView, email_verification, UserForgetPasswordView, \
    UserListView, deactivate_users
from django.contrib.auth import views as auth_views

app_name = UsersConfig.name

urlpatterns = [
    path('login/', LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', LogoutView.as_view(next_page='/'), name='logout'),
    path('register/', UserCreateView.as_view(), name='register'),
    path('update/<int:pk>/', UserUpdateView.as_view(), name='update'),
    path('profile/<int:pk>/', UserDetailView.as_view(), name='profile'),
    path('email_confirm/<str:token>/', email_verification, name='email_confirm'),
    path('deactivate_users/<int:pk>/', deactivate_users, name='deactivate_users'),
    path('users/', UserListView.as_view(), name='users'),

    # Маршруты для сброса пароля
    path('password_reset/', UserForgetPasswordView.as_view(), name='password_reset'),
    path('password_reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='password_reset_done.html'
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='password_reset_confirm.html',
        success_url=reverse_lazy('users:password_reset_complete')
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='password_reset_complete.html'
    ), name='password_reset_complete'),
]
