from django.contrib.auth import views as auth_views
from django.urls import path, reverse_lazy
from Accounts import views

urlpatterns = [
    path('', views.home_view, name="home"),
    path('about/', views.about_view, name="about"),
    path('recent/', views.recent_view, name="recent"),
    path('signup/', views.signup_view, name="signup"),
    path('login/', views.login_view, name="login"),
    path('logout/', views.logout_view, name="logout"),
    path('profile/', views.profile_view, name="profile"),
    path('password/', views.password_change_view, name="password_change"),
    path(
        'password-reset/',
        auth_views.PasswordResetView.as_view(
            template_name='Accounts/password_reset.html',
            email_template_name='Accounts/password_reset_email.html',
            subject_template_name='Accounts/password_reset_subject.txt',
            success_url=reverse_lazy('password_reset_done'),
        ),
        name='password_reset',
    ),
    path(
        'password-reset/sent/',
        auth_views.PasswordResetDoneView.as_view(
            template_name='Accounts/password_reset_done.html',
        ),
        name='password_reset_done',
    ),
    path(
        'password-reset/<uidb64>/<token>/',
        auth_views.PasswordResetConfirmView.as_view(
            template_name='Accounts/password_reset_confirm.html',
            success_url=reverse_lazy('password_reset_complete'),
        ),
        name='password_reset_confirm',
    ),
    path(
        'password-reset/complete/',
        auth_views.PasswordResetCompleteView.as_view(
            template_name='Accounts/password_reset_complete.html',
        ),
        name='password_reset_complete',
    ),
]