from enum import Enum
from typing import NamedTuple

from ${project_name}.app_settings.base import BaseSettings
from ${project_name}.app_settings.dev import AppSettings as DevSettings
from ${project_name}.app_settings.prod import AppSettings as ProdSettings


class RunMode(NamedTuple):
    settings: BaseSettings


class AppRunEnvironment(Enum):
    Dev = RunMode(settings=DevSettings())
    Prod = RunMode(settings=ProdSettings())
