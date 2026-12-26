from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from users.models import Profile
from users.forms import ProfileForm


@login_required
def profile(request):
    user = request.user
    profile = Profile.objects.get(user=user)
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            return redirect("users:profile")

    form = ProfileForm(instance=profile)

    return render(request, "users/profile.html", {"form": form})
