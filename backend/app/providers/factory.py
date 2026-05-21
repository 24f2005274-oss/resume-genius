from app.providers.base import AIProvider
from app.providers.local.client import LocalProvider
from app.core.config import settings

def get_provider(provider_name: str, api_key: str = None) -> AIProvider:
    if provider_name == "local":
        return LocalProvider()
    elif provider_name == "gemini":
        try:
            from app.providers.gemini.client import GeminiProvider
            return GeminiProvider(api_key=api_key or settings.GEMINI_API_KEY)
        except ImportError:
            print("Gemini provider not available. Falling back to local provider.")
            return LocalProvider()
    elif provider_name == "claude":
        try:
            from app.providers.claude.client import ClaudeProvider
            return ClaudeProvider(api_key=api_key or settings.CLAUDE_API_KEY)
        except ImportError:
            print("Claude provider not available. Falling back to local provider.")
            return LocalProvider()
    elif provider_name == "openai":
        try:
            from app.providers.openai.client import OpenAIProvider
            return OpenAIProvider(api_key=api_key or settings.OPENAI_API_KEY)
        except ImportError:
            print("OpenAI provider not available. Falling back to local provider.")
            return LocalProvider()
    else:
        return LocalProvider()  # Default to local provider
