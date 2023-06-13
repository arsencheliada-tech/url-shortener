import io

import qrcode
from fastapi import Depends, FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from . import service
from .config import CORS_ORIGINS
from .db import Base, engine, get_session
from .schemas import LinkCreate, LinkOut, LinkStats

Base.metadata.create_all(engine)

app = FastAPI(title="URL Shortener", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])


def _get_or_404(session: Session, code: str):
    link = service.get_link(session, code)
    if link is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Link not found")
    return link


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/links", response_model=LinkOut, status_code=status.HTTP_201_CREATED)
def create_link(data: LinkCreate, session: Session = Depends(get_session)) -> LinkOut:
    try:
        link = service.create_link(session, data)
    except service.AliasTakenError:
        raise HTTPException(status.HTTP_409_CONFLICT, "Alias is already taken")
    return service.to_out(link, 0)


@app.get("/api/links", response_model=list[LinkOut])
def list_links(session: Session = Depends(get_session)) -> list[LinkOut]:
    return service.list_links(session)


@app.get("/api/links/{code}/stats", response_model=LinkStats)
def link_stats(code: str, session: Session = Depends(get_session)) -> LinkStats:
    return service.build_stats(_get_or_404(session, code))


@app.get("/api/links/{code}/qr", responses={200: {"content": {"image/png": {}}}})
def link_qr(code: str, session: Session = Depends(get_session)) -> Response:
    link = _get_or_404(session, code)
    image = qrcode.make(service.to_out(link, 0).short_url)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return Response(buffer.getvalue(), media_type="image/png")


@app.delete("/api/links/{code}", status_code=status.HTTP_204_NO_CONTENT)
def delete_link(code: str, session: Session = Depends(get_session)) -> None:
    session.delete(_get_or_404(session, code))
    session.commit()


@app.get("/{code}")
def follow(code: str, request: Request, session: Session = Depends(get_session)) -> RedirectResponse:
    link = _get_or_404(session, code)
    if service.is_expired(link):
        raise HTTPException(status.HTTP_410_GONE, "Link has expired")
    service.register_click(session, link, request.headers.get("referer"), request.headers.get("user-agent"))
    return RedirectResponse(link.target_url, status_code=status.HTTP_307_TEMPORARY_REDIRECT)
