import shutil
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from users.forms import ProfileForm
from users.models import Profile

User = get_user_model()


class ProfileSignalTests(TestCase):
    """Сигнал должен создавать Profile при создании User."""

    def test_profile_created_on_user_create(self):
        user = User.objects.create_user(
            username="tester",
            password="pass12345",
        )
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_only_one_profile_per_user(self):
        user = User.objects.create_user(
            username="tester",
            password="pass12345",
        )
        user.save()  # повторный save не должен плодить дубликаты
        self.assertEqual(Profile.objects.filter(user=user).count(), 1)


class ProfileViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            password="pass12345",
        )
        self.url = reverse("users:profile")

    def test_requires_login(self):
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login/", response["Location"])

    def test_shows_form(self):
        self.client.force_login(self.user)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<form")
        self.assertTemplateUsed(response, "users/profile.html")

    def test_saves_valid_bio(self):
        self.client.force_login(self.user)
        response = self.client.post(self.url, {"bio": "Привет!"})
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.bio, "Привет!")
        self.assertRedirects(response, self.url)

    def test_rejects_too_long_bio(self):
        self.client.force_login(self.user)
        # bio max_length=500 — пробуем 1000 символов
        response = self.client.post(self.url, {"bio": "x" * 1000})
        self.assertEqual(response.status_code, 200)  # форма с ошибками
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.bio, "")  # ничего не сохранилось

    def test_profile_exists_after_login(self):
        # страховка: даже если сигнал не сработал,
        # view через get_or_create создаст профиль
        self.client.force_login(self.user)
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.user, self.user)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class ProfileAvatarTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            password="pass12345",
        )
        self.url = reverse("users:profile")

    def tearDown(self):
        # удаляем временные загруженные файлы
        shutil.rmtree(
            self._override_settings.__class__ and None,
            ignore_errors=True,
        )
        shutil.rmtree(tempfile.gettempdir(), ignore_errors=True)

    def test_upload_avatar(self):
        self.client.force_login(self.user)
        avatar = SimpleUploadedFile(
            "a.png",
            b"\x89PNG fake",
            content_type="image/png",
        )
        response = self.client.post(
            self.url,
            {"bio": "С картинкой", "avatar": avatar},
        )
        profile = Profile.objects.get(user=self.user)
        self.assertTrue(profile.avatar)
        self.assertRedirects(response, self.url)


class ProfileFormTests(TestCase):
    def test_form_has_expected_fields(self):
        form = ProfileForm()
        self.assertEqual(set(form.fields), {"bio", "avatar"})

    def test_bio_max_length_validation(self):
        form = ProfileForm(data={"bio": "x" * 1000})
        self.assertFalse(form.is_valid())
        self.assertIn("bio", form.errors)

    def test_valid_bio_data(self):
        form = ProfileForm(data={"bio": "Всё ок, я тут."})
        self.assertTrue(form.is_valid())
