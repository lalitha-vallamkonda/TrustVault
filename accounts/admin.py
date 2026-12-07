
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Document, DocumentPermission, AuditLog


admin.site.register(User, UserAdmin)
admin.site.register(Document)
admin.site.register(DocumentPermission)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'actor',
        'document',
        'action',
        'timestamp',
        'previous_hash',
        'record_hash',
    )

    readonly_fields = (
        'actor',
        'document',
        'action',
        'timestamp',
        'previous_hash',
        'record_hash',
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
