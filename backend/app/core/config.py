from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = "development"
    api_prefix: str = "/api"
    database_url: SecretStr | None = None
    database_ssl_root_cert: str | None = None
    openai_api_key: SecretStr | None = None
    intake_rate_limit_secret: SecretStr | None = None
    intake_model: str = "gpt-6-luna"
    intake_max_description_chars: int = 12_000
    intake_max_output_tokens: int = 2_048
    intake_rate_limit_per_hour: int = 10
    lead_rate_limit_secret: SecretStr | None = None
    lead_rate_limit_per_hour: int = 5
    resend_api_key: SecretStr | None = None
    resend_from_email: str | None = None
    public_app_url: str | None = None

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
