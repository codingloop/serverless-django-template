import logging
import os
import posixpath
from io import BytesIO

import boto3
from botocore.exceptions import ClientError

from common.utils.singleton import Singleton


class S3FileManager(Singleton):

    def __init__(self, region, access_key, secret_key, access_control: str = "private"):
        self.access_control = access_control
        self._s3 = boto3.client('s3', region_name=region, aws_access_key_id=access_key, aws_secret_access_key=secret_key)

    def _get_extra_args(self, **kwargs):
        return {
            **kwargs,
            'ACL': self.access_control
        }

    @staticmethod
    def _clean_name(name):
        """
        Cleans the name so that Windows style paths work
        """
        # Normalize Windows style paths
        clean_name = posixpath.normpath(name).replace('\\', '/')

        # os.path.normpath() can strip trailing slashes, so we implement
        # a workaround here.
        if name.endswith('/') and not clean_name.endswith('/'):
            # Add a trailing slash as it was stripped.
            clean_name += '/'
        return clean_name

    # def _normalize_name(self, name):
    #     """
    #     Normalizes the name so that paths like /path/to/ignored/../something.txt
    #     work. We check to make sure that the path pointed to is not outside
    #     the directory specified by the LOCATION setting.
    #     """
    #     try:
    #         return safe_join(self.location, name)
    #     except ValueError:
    #         raise SuspiciousOperation("Attempted access to '%s' denied." % name)

    def upload_file(self, bucket, file_name, object_name=None, **kwargs):
        if object_name is None:
            object_name = os.path.basename(file_name)
        object_name = self._clean_name(object_name)
        try:
            self._s3.upload_file(bucket, file_name, object_name, ExtraArgs=self._get_extra_args(**kwargs))
        except ClientError as e:
            logging.error(e)
            return False
        return True

    def upload_file_object(self, bucket, object_name, content, **kwargs):
        object_name = self._clean_name(object_name)
        try:
            self._s3.upload_fileobj(content, bucket, object_name, ExtraArgs=self._get_extra_args(**kwargs))

        except ClientError as e:
            logging.error(e)
            return False

        return True

    def download_file(self, bucket, object_name, file_name):
        self._s3.download_file(bucket, object_name, file_name)

    def download_file_into_object(self, bucket_name, file_name):
        file_name = self._clean_name(file_name)
        file_output = BytesIO()
        self._s3.download_fileobj(bucket_name, file_name, file_output)
        file_output.seek(0)
        return file_output

    def create_pre_signed_url(self, bucket_name, object_name, expiration=3600):
        object_name = self._clean_name(object_name)
        try:
            response = self._s3.generate_presigned_url('get_object',
                                                       Params={'Bucket': bucket_name, 'Key': object_name},
                                                       ExpiresIn=expiration
                                                       )
        except ClientError as e:
            logging.error(e)
            return None
        return response

    def get_file_header(self, bucket, file_name):
        file_name = self._clean_name(file_name)
        response = self._s3.head_object(Bucket=bucket, Key=file_name)
        return response

    def exists(self, bucket, name):
        try:
            self.get_file_header(bucket, name)
            return True
        except ClientError as error:
            if error.response['ResponseMetadata']['HTTPStatusCode'] == 404:
                return False

            # Some other error was encountered. Re-raise it.
            raise

    def get_file_size(self, bucket, name):
        file_info = self.get_file_header(bucket, name)
        return file_info['ContentLength']

    def delete_object(self, bucket_name, object_key):
        object_key = self._clean_name(object_key)
        self._s3.delete_object(Bucket=bucket_name, Key=object_key)
