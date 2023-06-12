import secrets
import string
from collections import Counter
from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .config import CODE_LENGTH, PUBLIC_BASE_URL
from .models import Click, Link
from .schemas import DailyClicks, LinkCreate, LinkOut, LinkStats

ALPHABET = string.ascii_letters + string.digits
RESERVED = {"api", "docs", "redoc", "openapi.json", "health"}


class AliasTakenError(Exception):
    pass


def _generate_code(session: Session) -> str:
    while True:
        code = "".join(secrets.choice(ALPHABET) for _ in range(CODE_LENGTH))
        if session.scalar(select(Link.id).where(Link.code == code)) is None:
            return code


def _as_aware(value: datetime | None) -> datetime | None:
    if value is None or value.tzinfo is not None:
        return value
    return value.replace(tzinfo=timezone.utc)


def is_expired(link: Link) -> bool:
    expires_at = _as_aware(link.expires_at)
    return expires_at is not None and expires_at <= datetime.now(timezone.utc)


def to_out(link: Link, clicks: int) -> LinkOut:
    return LinkOut(
        code=link.code,
        short_url=f"{PUBLIC_BASE_URL}/{link.code}",
        target_url=link.target_url,
        created_at=_as_aware(link.created_at),
        expires_at=_as_aware(link.expires_at),
        clicks=clicks,
    )


def create_link(session: Session, data: LinkCreate) -> Link:
    if data.alias:
        taken = data.alias.lower() in RESERVED or session.scalar(select(Link.id).where(Link.code == data.alias))
        if taken:
            raise AliasTakenError(data.alias)
        code = data.alias
    else:
        code = _generate_code(session)
    link = Link(code=code, target_url=str(data.url), expires_at=data.expires_at)
    session.add(link)
    session.commit()
    return link


def list_links(session: Session) -> list[LinkOut]:
    rows = session.execute(
        select(Link, func.count(Click.id))
        .outerjoin(Click)
        .group_by(Link.id)
        .order_by(Link.created_at.desc())
    ).all()
    return [to_out(link, clicks) for link, clicks in rows]


def get_link(session: Session, code: str) -> Link | None:
    return session.scalar(select(Link).where(Link.code == code))


def register_click(session: Session, link: Link, referrer: str | None, user_agent: str | None) -> None:
    session.add(Click(link_id=link.id, referrer=referrer, user_agent=user_agent))
    session.commit()


def build_stats(link: Link) -> LinkStats:
    per_day = Counter(c.clicked_at.date().isoformat() for c in link.clicks)
    referrers = Counter(c.referrer or "direct" for c in link.clicks)
    base = to_out(link, len(link.clicks))
    return LinkStats(
        **base.model_dump(),
        daily=[DailyClicks(date=d, clicks=n) for d, n in sorted(per_day.items())],
        top_referrers=referrers.most_common(5),
    )
