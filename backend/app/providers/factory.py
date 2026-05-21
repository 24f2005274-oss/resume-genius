from app.providers.base import AIProvider
from app.providers.gemini.client import GeminiProvider
from app.providers.claude.client import ClaudeProvider
from app.providers.openai.client import OpenAIProvider
from app.providers.local.client import LocalProvider
from app.core.config import settings

def get_provider(provider_name: str, api_key: str = None) -> AIProvider:
    if provider_name == "gemini":
        return GeminiProvider(api_key=api_key or settings.GEMINI_API_KEY)
    elif provider_name == "claude":
        return ClaudeProvider(api_key=api_key or settings.CLAUDE_API_KEY)
    elif provider_name == "openai":
        return OpenAIProvider(api_key=api_key or settings.OPENAI_API_KEY)
    elif provider_name == "local":
        return LocalProvider()
    else:
        raise ValueError("Invalid AI provider specified")
