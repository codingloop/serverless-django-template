from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import Storage
from django.utils.deconstruct import deconstructible

from ${project_name}.app_settings.base import BaseSettings
from common.utils.s3.file_manager import S3FileManager


@deconstructible
class S3FileStorage(Storage):

    def __init__(self):
        self.settings = settings.APP_SETTINGS  # type: BaseSettings
        self.s3 = S3FileManager(self.settings.aws_s3_region, self.settings.aws_access_key_id, self.settings.aws_secret_access_key)

    def _open(self, name, mode='rb'):
        return ContentFile(self.s3.download_file_into_object(self.settings.aws_s3_storage_bucket, name))

    def _save(self, name, content):
        self.s3.upload_file_object(self.settings.aws_s3_storage_bucket, name, content)
        return name

    def url(self, name):
        return self.s3.create_pre_signed_url(self.settings.aws_s3_storage_bucket, name)

    def exists(self, name):
        return self.s3.exists(self.settings.aws_s3_storage_bucket, name)

    def size(self, name):
        self.s3.get_file_size(self.settings.aws_s3_storage_bucket, name)

    def delete(self, name):
        self.s3.delete_object(self.settings.aws_s3_storage_bucket, name)

    def path(self, name):
        pass

    def listdir(self, path):
        pass

    def get_accessed_time(self, name):
        pass

    def get_created_time(self, name):
        pass

    def get_modified_time(self, name):
        pass
