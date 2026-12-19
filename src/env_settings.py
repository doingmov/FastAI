from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class DeepSeekSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_key: SecretStr
    max_connections: PositiveInt | None = None
    timeout: PositiveInt | None = None
    base_url: str = "https://api.deepseek.com/v1"
    model: str = "deepseek-chat"


class UnsplashSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    api_key: SecretStr
    max_connections: PositiveInt | None = None
    timeout: PositiveInt | None = None


class S3Settings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    endpoint_url: str
    aws_access_key: SecretStr
    aws_secret_key: SecretStr
    bucket_name: str
    region_name: str = "us-east-1"
    connect_timeout: PositiveInt | None = None
    read_timeout: PositiveInt | None = None
    max_connections: PositiveInt | None = None


class GotenbergSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    base_url: str
    max_connections: PositiveInt = 5
    timeout: PositiveInt = 10
    width: PositiveInt = 1000
    format: Literal["jpeg", "png", "webp"] = "png"
    wait_delay: PositiveInt = 8


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        env_ignore_empty=True,
        extra="forbid",
    )

    debug: bool = False
    deepseek: DeepSeekSettings
    unsplash: UnsplashSettings
    s3: S3Settings
    gotenberg: GotenbergSettings = Field(default_factory=GotenbergSettings)


def get_settings() -> Settings:
    return Settings()


if __name__ == "__main__":
    print(get_settings().model_dump_json(indent=2))
