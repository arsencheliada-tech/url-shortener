from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class LinkCreate(BaseModel):
    url: HttpUrl
    alias: str | None = Field(default=None, min_length=3, max_length=32, pattern=r"^[A-Za-z0-9_-]+$")
    expires_at: datetime | None = None


class LinkOut(BaseModel):
    code: str
    short_url: str
    target_url: str
    created_at: datetime
    expires_at: datetime | None
    clicks: int


class DailyClicks(BaseModel):
    date: str
    clicks: int


class LinkStats(LinkOut):
    daily: list[DailyClicks]
    top_referrers: list[tuple[str, int]]
