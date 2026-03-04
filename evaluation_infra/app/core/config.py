from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Evaluation Infra"
    debug: bool = False
    dataset_manager_url: str = "http://dataset_manager:8002"

    class Config:
        env_prefix = "EVAL_INFRA_"


settings = Settings()