import os


def setup_local_settings(env_path: str):
    try:
        with open(env_path, "r") as f:
            for line in f.readlines():
                try:
                    key, value = line.split("=", maxsplit=1)
                    os.environ[key.strip()] = value.strip()

                except (ValueError, AttributeError):
                    pass

    except FileNotFoundError:
        pass
