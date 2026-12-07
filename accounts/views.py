
from pathlib import Path

from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods

from .models import Document, AuditLog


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
