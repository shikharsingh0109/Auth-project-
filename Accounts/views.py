from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from Accounts.forms import LoginForm, ProfileForm, SignUpForm


def home_view(request):
    if request.user.is_authenticated:
        return render(request, 'Accounts/dashboard.html')
    return render(request, 'Accounts/home.html')


def about_view(request):
    return render(request, 'Accounts/about.html')


@login_required(login_url='login')
def recent_view(request):
    return render(request, 'Accounts/recent.html')


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = SignUpForm(request.POST if request.method == 'POST' else None)
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, "Your account is ready. Sign in to get started.")
            return redirect('login')
        messages.error(request, "Please check the fields below and try again.")

    return render(request, 'Accounts/signup.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = LoginForm(request, data=request.POST if request.method == 'POST' else None)
    if request.method == 'POST':
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, "Welcome back.")
            next_url = request.POST.get('next') or request.GET.get('next')
            if next_url and url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect('home')
        messages.error(request, "We couldn't sign you in with those details.")

    return render(request, 'Accounts/login.html', {
        'form': form,
        'next': request.POST.get('next') or request.GET.get('next', ''),
    })


@login_required(login_url='login')
@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, "You've been signed out.")
    return redirect('home')


@login_required(login_url='login')
def profile_view(request):
    form = ProfileForm(
        request.POST if request.method == 'POST' else None,
        instance=request.user,
    )
    if request.method == 'POST':
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect('profile')
        messages.error(request, "Please check the fields below and try again.")
    return render(request, 'Accounts/profile.html', {'form': form})


@login_required(login_url='login')
def password_change_view(request):
    form = PasswordChangeForm(
        request.user,
        request.POST if request.method == 'POST' else None,
    )
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            messages.success(request, "Your password has been updated.")
            return redirect('profile')
        messages.error(request, "Please check your current password and try again.")

    return render(request, 'Accounts/password.html', {'form': form})
