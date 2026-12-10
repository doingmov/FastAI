from pydantic import BaseModel, ConfigDict, PositiveInt, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class DeepSeekSettings(BaseModel):
    model_config = ConfigDict(extra='forbid')

    api_key: SecretStr
    max_connections: PositiveInt | None = None
    base_url: str = 'https://api.deepseek.com/v1'
    model: str = 'deepseek-chat'


class UnsplashSettings(BaseModel):
    model_config = ConfigDict(extra='forbid')

    api_key: SecretStr
    max_connections: PositiveInt | None = None
    timeout: PositiveInt | None = None


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        env_nested_delimiter='__',
        extra='ignore',
    )

    debug: bool = False
    deepseek: DeepSeekSettings | None = None
    unsplash: UnsplashSettings | None = None


def get_settings() -> Settings:
    return Settings()


if __name__ == '__main__':
    print(get_settings().model_dump_json(indent=2))
