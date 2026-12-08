
from django.test import TestCase
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from .models import User, Document, DocumentPermission, AuditLog, verify_audit_chain


class DocumentSecurityTests(TestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="owner",
            password="OwnerPass123"
        )

        self.recipient = User.objects.create_user(
            username="recipient",
            password="RecipientPass123"
        )

        self.other_user = User.objects.create_user(
            username="other",
            password="OtherPass123"
        )

        self.document = Document.objects.create(
            owner=self.owner,
            title="Test Document",
            file=SimpleUploadedFile(
                "test.txt",
                b"This is a test document.",
                content_type="text/plain"
            )
        )

    def test_owner_can_view_document(self):
        self.client.force_login(self.owner)

        response = self.client.get(
            reverse("view_document", args=[self.document.id])
        )

        self.assertEqual(response.status_code, 200)

    def test_unauthorized_user_cannot_view_document(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse("view_document", args=[self.document.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_shared_user_can_view_document(self):
        DocumentPermission.objects.create(
            document=self.document,
            user=self.recipient,
            permission="view"
        )

        self.client.force_login(self.recipient)

        response = self.client.get(
            reverse("view_document", args=[self.document.id])
        )

        self.assertEqual(response.status_code, 200)

    def test_view_only_user_cannot_download_document(self):
        DocumentPermission.objects.create(
            document=self.document,
            user=self.recipient,
            permission="view"
        )

        self.client.force_login(self.recipient)

        response = self.client.get(
            reverse("download_document", args=[self.document.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_download_permission_allows_download(self):
        DocumentPermission.objects.create(
            document=self.document,
            user=self.recipient,
            permission="download"
        )

        self.client.force_login(self.recipient)

        response = self.client.get(
            reverse("download_document", args=[self.document.id])
        )

        self.assertEqual(response.status_code, 200)

    def test_revoked_user_cannot_view_document(self):
        permission = DocumentPermission.objects.create(
            document=self.document,
            user=self.recipient,
            permission="view"
        )

        permission.delete()

        self.client.force_login(self.recipient)

        response = self.client.get(
            reverse("view_document", args=[self.document.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_non_owner_cannot_open_share_page(self):
        self.client.force_login(self.other_user)

        response = self.client.get(
            reverse("share_document", args=[self.document.id])
        )

        self.assertEqual(response.status_code, 404)

    def test_audit_chain_is_valid(self):
        AuditLog.objects.create(
            actor=self.owner,
            document=self.document,
            action="upload"
        )

        self.assertTrue(verify_audit_chain())
