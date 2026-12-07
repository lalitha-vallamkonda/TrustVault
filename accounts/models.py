
import hashlib
import json

from django.db import models, transaction
from django.contrib.auth.models import AbstractUser
from django.utils import timezone


class User(AbstractUser):
    pass


class Document(models.Model):
    owner = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='private_documents/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class DocumentPermission(models.Model):
    PERMISSION_CHOICES = [
        ('view', 'View'),
        ('download', 'Download'),
    ]

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name='permissions'
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='shared_documents'
    )
    permission = models.CharField(
        max_length=10,
        choices=PERMISSION_CHOICES
    )
    granted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('document', 'user')

    def __str__(self):
        return f"{self.user.username} - {self.document.title} ({self.permission})"


class AuditLog(models.Model):
    ACTION_CHOICES = [
        ('upload', 'Upload'),
        ('view', 'View'),
        ('download', 'Download'),
        ('share', 'Share'),
        ('revoke', 'Revoke'),
        ('delete', 'Delete'),
    ]

    actor = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='audit_logs'
    )
    document = models.ForeignKey(
        Document,
        on_delete=models.PROTECT,
        related_name='audit_logs'
    )
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES
    )
    timestamp = models.DateTimeField(
        default=timezone.now,
        editable=False
    )
    previous_hash = models.CharField(
        max_length=64,
        default='GENESIS',
        editable=False
    )
    record_hash = models.CharField(
        max_length=64,
        blank=True,
        editable=False
    )

    class Meta:
        ordering = ['id']

    def calculate_hash(self):
        data = {
            'id': self.pk,
            'actor_id': self.actor_id,
            'document_id': self.document_id,
            'action': self.action,
            'timestamp': self.timestamp.isoformat(),
            'previous_hash': self.previous_hash,
        }

        serialized_data = json.dumps(
            data,
            sort_keys=True,
            separators=(',', ':')
        )

        return hashlib.sha256(
            serialized_data.encode('utf-8')
        ).hexdigest()

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValueError("Audit logs cannot be modified.")

        with transaction.atomic():
            # Lock the most recent record while creating the next link.
            previous_record = (
                AuditLog.objects
                .select_for_update()
                .order_by('-id')
                .first()
            )

            if previous_record:
                self.previous_hash = previous_record.record_hash
            else:
                self.previous_hash = 'GENESIS'

            self.timestamp = timezone.now()

            # Allocate a primary key before calculating the hash.
            super().save(*args, **kwargs)

            self.record_hash = self.calculate_hash()

            # Update only the hash field for this new record.
            AuditLog.objects.filter(pk=self.pk).update(
                record_hash=self.record_hash
            )

    def delete(self, *args, **kwargs):
        raise ValueError("Audit logs cannot be deleted.")

    def __str__(self):
        return f"{self.actor.username} - {self.action}"

def verify_audit_chain():
    previous_hash = 'GENESIS'

    logs = AuditLog.objects.order_by('id')

    for log in logs:
        if log.previous_hash != previous_hash:
            return False

        expected_hash = log.calculate_hash()

        if log.record_hash != expected_hash:
            return False

        previous_hash = log.record_hash

    return True
def verify_audit_chain():
    previous_hash = 'GENESIS'
    logs = AuditLog.objects.order_by('id')

    for log in logs:
        if log.previous_hash != previous_hash:
            return False

        expected_hash = log.calculate_hash()

        if log.record_hash != expected_hash:
            return False

        previous_hash = log.record_hash

    return True
