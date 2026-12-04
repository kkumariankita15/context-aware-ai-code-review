import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    app_name = os.getenv(
        "APP_NAME",
        "Context-Aware AI Code Review"
    )

    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql://code_review:YOUR_PASSWORD@localhost:5432/code_review_db"
    )

    knowledge_dir = os.getenv(
        "KNOWLEDGE_DIR",
        "./knowledge"
    )

    github_token = os.getenv(
        "GITHUB_TOKEN",
        ""
    )

    github_webhook_secret = os.getenv(
        "GITHUB_WEBHOOK_SECRET",
        ""
    )

    openai_api_key = os.getenv(
        "OPENAI_API_KEY",
        ""
    )

    openai_model = os.getenv(
        "OPENAI_MODEL",
        "gpt-4o-mini"
    )

    llm_provider = os.getenv(
        "LLM_PROVIDER",
        "openai"
    ).strip().lower()

    ollama_base_url = os.getenv(
        "OLLAMA_BASE_URL",
        "http://localhost:11434/v1"
    )

    ollama_api_key = os.getenv(
        "OLLAMA_API_KEY",
        "ollama"
    )

    ollama_model = os.getenv(
        "OLLAMA_MODEL",
        "llama3.2"
    )

    cors_origins = [
        x.strip()
        for x in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:4200"
        ).split(",")
    ]

    @property
    def llm_enabled(self) -> bool:
        if self.llm_provider == "openai":
            return bool(self.openai_api_key)
        if self.llm_provider == "ollama":
            return bool(self.ollama_base_url and self.ollama_model)
        raise ValueError("LLM_PROVIDER must be either 'openai' or 'ollama'.")


settings = Settings()
