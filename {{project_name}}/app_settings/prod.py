from ${project_name}.app_settings.base import BaseSettings
from common.utils.singleton import Singleton


class AppSettings(Singleton, BaseSettings):
    allowed_hosts = []
    debug = False
    env = dict()
    db_host = ''
    db_port = ''
    aws_s3_storage_bucket = 'in.your_domain.prod'
