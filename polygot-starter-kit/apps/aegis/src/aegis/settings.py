from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    log_level: str = 'INFO'

    # Auth: "disabled" (dev) | "enforce" (require a valid bearer token).
    auth_mode: str = 'disabled'
    # JSON map of token -> roles, e.g. {"dev-token": ["admin"]}.
    auth_keys: str = ''

    # OSS-first: default to self-hosted open weights; frontier is the paid fallback.
    llm_provider: str = 'self'  # "self" (vLLM/Ollama) | "frontier" (OpenAI/Anthropic/Gemini)
    litellm_base_url: str = 'http://localhost:4000'  # LiteLLM gateway (routes OSS + frontier)

    # Consortium data is the unavoidable paid fallback; open data is the default.
    kyc_data_provider: str = 'open'  # "open" (OpenSanctions) | "paid" (ComplyAdvantage/Alloy/Unit21)


settings = Settings()