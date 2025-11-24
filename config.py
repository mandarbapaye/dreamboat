"""Configuration management for Reddit Signal Detector."""
import os
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from pydantic import BaseModel, Field, validator


# Load environment variables
load_dotenv()


class RedditConfig(BaseModel):
    """Reddit API configuration."""
    client_id: str = Field(..., description="Reddit API client ID")
    client_secret: str = Field(..., description="Reddit API client secret")
    user_agent: str = Field(..., description="Reddit API user agent")

    @classmethod
    def from_env(cls) -> "RedditConfig":
        """Load Reddit config from environment variables."""
        client_id = os.getenv("REDDIT_CLIENT_ID")
        client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        user_agent = os.getenv("REDDIT_USER_AGENT")

        if not all([client_id, client_secret, user_agent]):
            raise ValueError(
                "Missing Reddit API credentials. Please set REDDIT_CLIENT_ID, "
                "REDDIT_CLIENT_SECRET, and REDDIT_USER_AGENT in your .env file."
            )

        return cls(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )


class ClaudeConfig(BaseModel):
    """Anthropic Claude API configuration."""
    api_key: str = Field(..., description="Anthropic API key")
    model: str = Field(
        default="claude-3-5-sonnet-20241022",
        description="Claude model to use"
    )
    max_retries: int = Field(default=3, description="Max retries for API calls")

    @classmethod
    def from_env(cls) -> "ClaudeConfig":
        """Load Claude config from environment variables."""
        api_key = os.getenv("ANTHROPIC_API_KEY")

        if not api_key:
            raise ValueError(
                "Missing Anthropic API key. Please set ANTHROPIC_API_KEY in your .env file."
            )

        return cls(
            api_key=api_key,
            model=os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022"),
            max_retries=int(os.getenv("MAX_RETRIES", "3"))
        )


class SearchConfig(BaseModel):
    """Search parameters configuration."""
    subreddits: list[str] = Field(default_factory=list, description="Target subreddits")
    queries: list[str] = Field(default_factory=list, description="Search queries")
    time_window: str = Field(default="6months", description="Time window for search")
    min_upvotes: int = Field(default=5, description="Minimum upvotes threshold")
    min_comments: int = Field(default=3, description="Minimum comments threshold")

    @validator("time_window")
    def validate_time_window(cls, v):
        """Validate time window value."""
        valid_windows = ["hour", "day", "week", "month", "year", "all"]
        # Also support "6months" format
        if v.replace("months", "month") not in valid_windows and v not in valid_windows:
            raise ValueError(f"Invalid time window: {v}")
        return v

    @classmethod
    def from_env(cls) -> "SearchConfig":
        """Load search config from environment variables with defaults."""
        return cls(
            min_upvotes=int(os.getenv("MIN_UPVOTES", "5")),
            min_comments=int(os.getenv("MIN_COMMENTS", "3")),
            time_window=os.getenv("TIME_WINDOW", "6months")
        )


class Config(BaseModel):
    """Master configuration."""
    reddit: RedditConfig
    claude: ClaudeConfig
    search: SearchConfig
    output_dir: Path = Field(default=Path("./reports"), description="Output directory")

    @classmethod
    def load(cls) -> "Config":
        """Load configuration from environment."""
        config = cls(
            reddit=RedditConfig.from_env(),
            claude=ClaudeConfig.from_env(),
            search=SearchConfig.from_env()
        )

        # Create output directory if it doesn't exist
        config.output_dir.mkdir(exist_ok=True)

        return config
