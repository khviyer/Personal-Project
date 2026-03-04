from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Dataset Manager"
    debug: bool = False

    class Config:
        env_prefix = "DATASET_MGR_"


settings = Settings()