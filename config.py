import os

# OpenAI (extraction)
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

# Perplexity (URL discovery + optional extraction)
PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")
PERPLEXITY_BASE_URL = os.getenv("PERPLEXITY_BASE_URL", "https://api.perplexity.ai")
PERPLEXITY_MODEL = os.getenv("PERPLEXITY_MODEL", "sonar-pro")

# HTTP fetching
HTTP_TIMEOUT_SECS = int(os.getenv("HTTP_TIMEOUT_SECS", "25"))
USER_AGENT = os.getenv(
    "USER_AGENT",
    "Mozilla/5.0 (compatible; MenuExtractor/3.0; +https://example.com/bot)"
)

# Crawl limits
MAX_CRAWL_PAGES = int(os.getenv("MAX_CRAWL_PAGES", "25"))
MAX_CRAWL_CHARS = int(os.getenv("MAX_CRAWL_CHARS", "220000"))  # cap text sent to LLM
