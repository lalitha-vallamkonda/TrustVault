
import mimetypes

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from supabase import create_client


class SupabaseStorage(Storage):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.client = create_client(
            settings.SUPABASE_URL,
            settings.SUPABASE_KEY
        )
        self.bucket = settings.SUPABASE_BUCKET

    def _save(self, name, content):
        file_data = b"".join(content.chunks())

        content_type, _ = mimetypes.guess_type(name)

        self.client.storage.from_(self.bucket).upload(
            path=name,
            file=file_data,
            file_options={
                "content-type": content_type or "application/octet-stream",
                "upsert": "false"
            }
        )

        return name

    def _open(self, name, mode="rb"):
        file_data = self.client.storage.from_(
            self.bucket
        ).download(name)

        return ContentFile(file_data, name=name)

    def exists(self, name):
        if not name:
            return False

        folder, _, filename = name.rpartition("/")

        files = self.client.storage.from_(
            self.bucket
        ).list(folder)

        return any(
            item.get("name") == filename
            for item in files
        )

    def delete(self, name):
        self.client.storage.from_(
            self.bucket
        ).remove([name])

    def url(self, name):
        raise ValueError(
            "Public URLs are disabled for private documents."
        )
