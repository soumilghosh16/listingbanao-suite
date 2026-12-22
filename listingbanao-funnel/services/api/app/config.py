from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    razorpay_key_id: str = ""
    razorpay_key_secret: str = ""
    razorpay_webhook_secret: str = ""
    app_base_url: str = "http://localhost:3000"
    api_public_url: str = "http://localhost:8080"
    jwt_secret: str = "dev-secret-change-in-production"
    database_url: str = "sqlite:///./listingbanao_funnel.db"
    installer_download_url: str = "https://example.com/ListingBanao-Setup.exe"
    from_email: str = "orders@listingbanao.in"
    resend_api_key: str = ""
    mock_payments: bool = True


settings = Settings()
