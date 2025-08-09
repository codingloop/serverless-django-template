import os


class BaseSettings:
    allowed_hosts = list()
    debug = False
    db_host = ''
    db_port = ''
    db_name = ''
    aws_s3_storage_bucket = ''
    aws_s3_region = 'us-east-1'

    # Logging section
    logging_enabled = True
    log_level = "INFO"
    log_path = "/var/log/app-logs"

    @property
    def secret_key(self):
        return os.environ.get('SECRET_KEY', 'junk')

    @property
    def db_user(self):
        return os.environ.get('DB_USER', '')

    @property
    def db_password(self):
        return os.environ.get('DB_PASSWORD', '')

    @property
    def aws_access_key_id(self):
        return os.environ.get('AWS_ACCESS_KEY_ID', '')

    @property
    def aws_secret_access_key(self):
        return os.environ.get('AWS_SECRET_ACCESS_KEY', '')
