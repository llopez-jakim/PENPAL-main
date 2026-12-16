"""Settings, read from environment variables with defaults for a fresh XAMPP install."""
import os
from dataclasses import dataclass, field


@dataclass(frozen=True)
class DatabaseConfig:
    host: str = "localhost"
    port: int = 3306
    user: str = "root"
    password: str = ""
    name: str = "penpaldbaccount"

    @classmethod
    def from_env(cls):
        return cls(
            host=os.environ.get("PENPAL_DB_HOST", cls.host),
            port=int(os.environ.get("PENPAL_DB_PORT", cls.port)),
            user=os.environ.get("PENPAL_DB_USER", cls.user),
            password=os.environ.get("PENPAL_DB_PASSWORD", cls.password),
            name=os.environ.get("PENPAL_DB_NAME", cls.name),
        )

    def connect_args(self):
        """Keyword arguments for mysql.connector.connect()."""
        return {"host": self.host, "port": self.port, "user": self.user,
                "password": self.password, "database": self.name}


@dataclass(frozen=True)
class Config:
    database: DatabaseConfig = field(default_factory=DatabaseConfig)
    secret_key: str = "PenpalApp"
    host: str = "127.0.0.1"
    port: int = 5000
    debug: bool = True

    @classmethod
    def from_env(cls):
        return cls(
            database=DatabaseConfig.from_env(),
            secret_key=os.environ.get("PENPAL_SECRET_KEY", cls.secret_key),
            port=int(os.environ.get("PENPAL_API_PORT", cls.port)),
        )
