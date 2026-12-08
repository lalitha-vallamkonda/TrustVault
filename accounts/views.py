from django.contrib.auth import login
from .forms import RegisterForm

from .models import Document, DocumentPermission, AuditLog, User
from pathlib import Path
import mimetypes

from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_http_methods

from .models import Document, DocumentPermission, AuditLog


ALLOWED_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.txt',
    '.jpg', '.jpeg', '.png'
}

MAX_FILE_SIZE = 5 * 1024 * 1024


@login_required
@require_http_methods(["GET", "POST"])
def upload_document(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        uploaded_file = request.FILES.get("file")

        if not title or not uploaded_file:
            return render(request, "accounts/upload.html", {
                "error": "Please provide a title and select a file."
            })

        extension = Path(uploaded_file.name).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            return render(request, "accounts/upload.html", {
                "error": "This file type is not allowed."
            })

        if uploaded_file.size > MAX_FILE_SIZE:
            return render(request, "accounts/upload.html", {
                "error": "File size must not exceed 5 MB."
            })

        document = Document.objects.create(
            owner=request.user,
            title=title,
            file=uploaded_file
        )

        try:
            AuditLog.objects.create(
                actor=request.user,
                document=document,
                action="upload"
            )
        except Exception:
            document.file.delete(save=False)
            document.delete()
            raise

        return redirect("my_documents")

    return render(request, "accounts/upload.html")


@login_required
def my_documents(request):
    documents = Document.objects.filter(
        owner=request.user
    ).order_by('-uploaded_at')

    return render(request, "accounts/my_documents.html", {
        "documents": documents
    })


@login_required
def view_document(request, document_id):
    document = get_object_or_404(Document, id=document_id)

    is_owner = document.owner_id == request.user.id

    has_permission = DocumentPermission.objects.filter(
        document=document,
        user=request.user,
        permission__in=["view", "download"]
    ).exists()

    if not is_owner and not has_permission:
        raise Http404("Document not found.")

    if not document.file or not document.file.storage.exists(document.file.name):
        raise Http404("File not found.")

    AuditLog.objects.create(
        actor=request.user,
        document=document,
        action="view"
    )

    content_type, _ = mimetypes.guess_type(document.file.name)

    return FileResponse(
        document.file.open("rb"),
        as_attachment=False,
        filename=Path(document.file.name).name,
        content_type=content_type or "application/octet-stream"
    )


@login_required
def download_document(request, document_id):
    document = get_object_or_404(Document, id=document_id)

    is_owner = document.owner_id == request.user.id

    has_permission = DocumentPermission.objects.filter(
        document=document,
        user=request.user,
        permission='download'
    ).exists()

    if not is_owner and not has_permission:
        raise Http404("Document not found.")

    if not document.file or not document.file.storage.exists(document.file.name):
        raise Http404("File not found.")

    AuditLog.objects.create(
        actor=request.user,
        document=document,
        action="download"
    )

    return FileResponse(
        document.file.open("rb"),
        as_attachment=True,
        filename=Path(document.file.name).name
    )

@login_required
@require_http_methods(["GET", "POST"])
def share_document(request, document_id):
    document = get_object_or_404(
        Document,
        id=document_id,
        owner=request.user
    )

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        permission = request.POST.get("permission", "")

        if permission not in ["view", "download"]:
            return render(request, "accounts/share.html", {
                "document": document,
                "error": "Please select a valid permission."
            })

        try:
            recipient = User.objects.get(username=username)
        except User.DoesNotExist:
            return render(request, "accounts/share.html", {
                "document": document,
                "error": "User does not exist."
            })

        if recipient == request.user:
            return render(request, "accounts/share.html", {
                "document": document,
                "error": "You cannot share a document with yourself."
            })

        permission_obj, created = DocumentPermission.objects.get_or_create(
            document=document,
            user=recipient,
            defaults={"permission": permission}
        )

        if not created and permission_obj.permission != permission:
            permission_obj.permission = permission
            permission_obj.save(update_fields=["permission"])
            AuditLog.objects.create(
                actor=request.user,
                document=document,
                action="share"
            )

        elif created:
            AuditLog.objects.create(
                actor=request.user,
                document=document,
                action="share"
            )

        return redirect("my_documents")

    return render(request, "accounts/share.html", {
        "document": document
    })


@login_required
@require_http_methods(["POST"])
def revoke_access(request, document_id, user_id):
    document = get_object_or_404(
        Document,
        id=document_id,
        owner=request.user
    )

    permission_obj = get_object_or_404(
        DocumentPermission,
        document=document,
        user_id=user_id
    )

    permission_obj.delete()

    AuditLog.objects.create(
        actor=request.user,
        document=document,
        action="revoke"
    )

    return redirect("my_documents")

@login_required
def shared_with_me(request):
    permissions = DocumentPermission.objects.filter(
        user=request.user
    ).select_related('document', 'document__owner')

    return render(request, "accounts/shared_with_me.html", {
        "permissions": permissions
    })

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("my_documents")
    else:
        form = RegisterForm()

    return render(
        request,
        "accounts/register.html",
        {"form": form}
    )

