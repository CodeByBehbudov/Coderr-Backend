from io import BytesIO
from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase


User = get_user_model()


class ProfileUploadTestCase(APITestCase):
    """Test profile image uploads."""

    def setUp(self):
        """Prepare a user and temporary media storage."""
        directory = self.enterContext(TemporaryDirectory())
        self.enterContext(override_settings(MEDIA_ROOT=directory))
        self.user = User.objects.create_user(
            username="uploaduser",
            type="business",
        )
        self.client.force_authenticate(user=self.user)
        self.url = f"/api/profile/{self.user.id}/"

    def create_image(self):
        """Generate a valid PNG image for testing."""
        buffer = BytesIO()
        Image.new("RGB", (100, 100)).save(buffer, format="PNG")
        return SimpleUploadedFile(
            "profile.png",
            buffer.getvalue(),
            content_type="image/png",
        )

    def test_valid_image_upload(self):
        """Accept and store a valid profile image."""
        response = self.client.patch(
            self.url,
            {"file": self.create_image()},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.user.profile.refresh_from_db()
        image = self.user.profile.file
        self.assertTrue(image.storage.exists(image.name))
        self.assertTrue(response.data["file"])

    def test_invalid_image_upload(self):
        """Reject files that are not valid images."""
        file = SimpleUploadedFile(
            "invalid.png",
            b"invalid image content",
            content_type="image/png",
        )
        response = self.client.patch(
            self.url, {"file": file}, format="multipart"
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("file", response.data)
