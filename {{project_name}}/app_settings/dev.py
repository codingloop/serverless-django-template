from ${project_name}.app_settings.base import BaseSettings
from common.utils.singleton import Singleton


class AppSettings(Singleton, BaseSettings):
    allowed_hosts = []
    debug = True
    db_host = ''
    db_port = 5432
    db_name = ''
    logging_enabled = False
    aws_s3_storage_bucket = ''
