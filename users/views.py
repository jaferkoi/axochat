from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import (
    LoginView as AuthLoginView,
    LogoutView as AuthLogoutView,
)
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from users.forms import ProfileForm, SignUpForm
from users.models import Profile


def home(request):
    return render(request, "home.html")


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Добро пожаловать!")
            return redirect("users:profile")

    form = SignUpForm()
    return render(request, "users/signup.html", {"form": form})


@login_required
def profile(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль сохранён!")
            return redirect("users:profile")

    form = ProfileForm(instance=profile)
    return render(
        request,
        "users/profile.html",
        {
            "form": form,
            "profile": profile,
        },
    )


class LoginView(AuthLoginView):
    template_name = "users/login.html"
    redirect_authenticated_user = True


class LogoutView(AuthLogoutView):
    next_page = reverse_lazy("users:login")
