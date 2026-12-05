import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    data_directory: Path

    @property
    def database_path(self) -> Path:
        return self.data_directory / "inventra.sqlite3"

    @property
    def log_path(self) -> Path:
        return self.data_directory / "logs" / "inventra.log"

    @classmethod
    def from_environment(cls) -> "Settings":
        configured_directory = os.environ.get("INVENTRA_DATA_DIR")
        if configured_directory:
            data_directory = Path(configured_directory).expanduser()
        else:
            local_app_data = os.environ.get("LOCALAPPDATA")
            if local_app_data:
                data_directory = Path(local_app_data) / "Inventra"
            else:
                data_directory = Path.home() / "AppData" / "Local" / "Inventra"
        return cls(data_directory=data_directory)
