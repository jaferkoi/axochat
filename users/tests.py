import shutil
import tempfile
import io
from PIL import Image

from django.core.files.uploadedfile import SimpleUploadedFile
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.urls import reverse

from users.forms import ProfileForm
from users.models import Profile

User = get_user_model()


def make_test_image():
    """Настоящий PNG: ImageField проверяет файл через Pillow."""
    buffer = io.BytesIO()
    Image.new("RGB", (1, 1), "red").save(buffer, format="PNG")
    return SimpleUploadedFile(
        "a.png",
        buffer.getvalue(),
        content_type="image/png",
    )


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
        old_bio = Profile.objects.get(user=self.user).bio
        response = self.client.post(self.url, {"bio": "x" * 1000})
        self.assertEqual(response.status_code, 200)  # форма с ошибками
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.bio, old_bio)  # значение не изменилось

    def test_profile_exists_after_login(self):
        # страховка: даже если сигнал не сработал,
        # view через get_or_create создаст профиль
        self.client.force_login(self.user)
        profile = Profile.objects.get(user=self.user)
        self.assertEqual(profile.user, self.user)


class ProfileAvatarTests(TestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.media_root = tempfile.mkdtemp()
        cls._media_override = override_settings(MEDIA_ROOT=cls.media_root)
        cls._media_override.enable()

    @classmethod
    def tearDownClass(cls):
        cls._media_override.disable()
        shutil.rmtree(cls.media_root, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.user = User.objects.create_user(
            username="tester",
            password="pass12345",
        )
        self.url = reverse("users:profile")

    def test_upload_avatar(self):
        self.client.force_login(self.user)
        response = self.client.post(
            self.url,
            {"bio": "С картинкой", "avatar": make_test_image()},
        )
        if response.status_code == 200 and response.context:
            form = response.context["form"]
            self.fail(f"Форма не прошла валидацию: {form.errors}")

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
