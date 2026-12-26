from django import forms

from users.models import Profile


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = (
            "bio",
            "avatar",
        )
        labels = {
            "bio": "О себе",
            "avatar": "Фото профиля",
        }
        widgets = {
            "bio": forms.Textarea(attrs={"rows": 4, "class": "form-control"}),
            "avatar": forms.FileInput(attrs={"class": "form-control"}),
        }
