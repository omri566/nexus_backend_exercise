from functools import lru_cache

from pydantic import AnyHttpUrl, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = Field(min_length=1)
    test_database_url: str = Field(min_length=1)
    admin_api_token: str = Field(min_length=1)
    reseller_api_token: str = Field(min_length=1)
    frontend_origin: AnyHttpUrl

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def tokens_must_differ(self) -> "Settings":
        if self.admin_api_token == self.reseller_api_token:
            raise ValueError("ADMIN_API_TOKEN and RESELLER_API_TOKEN must differ")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
