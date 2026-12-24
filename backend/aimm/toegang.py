"""Single-user toegang voor de HTTP-API, uit AIMM-archief."""

import os
import re
import time
from urllib.parse import urlsplit

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field, SecretStr, ValidationInfo, field_validator

from .auth import issue_session_token, key_matches, session_token_valid

API_KEY_MIN_LENGTH = 64
_LOCAL_NAME = r"(?:127\.0\.0\.1|(?:[a-z0-9-]+\.)*localhost)"


def _origin(value: str) -> str:
    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("moet een origin zijn, zoals http://127.0.0.1:8504")
    if parts.path or parts.query or parts.fragment or parts.username or parts.password:
        raise ValueError("alleen schema, host en poort; geen pad of andere delen")
    return value


class AuthSettings(BaseModel):
    """Single-user toegang; alleen de API heeft dit nodig."""

    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)

    api_key: SecretStr = Field(min_length=API_KEY_MIN_LENGTH)
    web_origin: str
    # Optionele HTTPS-origin voor andere apparaten, zie README.
    private_origin: str | None = None
    session_days: int = Field(default=30, ge=1, le=365)
    local_trust: bool = False

    @field_validator("web_origin")
    @classmethod
    def _require_origin(cls, value: str) -> str:
        return _origin(value)

    @field_validator("private_origin")
    @classmethod
    def _require_https_origin(cls, value: str | None) -> str | None:
        if not value:
            return None
        parts = urlsplit(_origin(value))
        if parts.scheme != "https":
            raise ValueError("moet een https-origin zijn")
        try:
            port = parts.port
        except ValueError:
            raise ValueError("vereist een geldige poort") from None
        # Zoals de browser de Origin-header schrijft: host in kleine letters, zonder 443.
        host = f"[{parts.hostname}]" if ":" in (parts.hostname or "") else parts.hostname
        return f"https://{host}" + ("" if port in {None, 443} else f":{port}")

    @field_validator("local_trust", mode="before")
    @classmethod
    def _require_local_origin(cls, value: object, info: ValidationInfo) -> bool:
        if value is not True and value != "1":
            return False
        origin = urlsplit(info.data.get("web_origin", ""))
        if origin.scheme != "http" or not re.fullmatch(_LOCAL_NAME, origin.hostname or ""):
            raise ValueError("vereist een lokale http-origin in AIMM_WEB_ORIGIN")
        try:
            _ = origin.port
        except ValueError:
            raise ValueError("vereist een geldige poort in AIMM_WEB_ORIGIN") from None
        return True

    @property
    def secure_cookie(self) -> bool:
        """`Secure` zodra de web-origin HTTPS gebruikt."""
        return self.web_origin.startswith("https://")


SESSION_COOKIE = "aimm_session"
_API_PREFIX = "/api/v1"
_UNLOCK_PATH = f"{_API_PREFIX}/auth/unlock"
_SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=401, detail="Niet ontgrendeld", headers={"WWW-Authenticate": "Bearer"}
    )


def _local_hosts(web_origin: str) -> re.Pattern[str] | None:
    """Elke naam voor deze computer op de poort van een lokale web-origin. De browser ziet
    `127.0.0.1`, `localhost` en `<naam>.localhost` als verschillende origins."""
    parts = urlsplit(web_origin)
    if parts.scheme != "http" or not re.fullmatch(_LOCAL_NAME, parts.hostname or ""):
        return None
    port = "" if parts.port is None else f":{parts.port}"
    return re.compile(_LOCAL_NAME + port)


class _Access:
    """Single-user toegang aan de HTTP-grens, vóór elke use-case."""

    def __init__(self, auth: AuthSettings) -> None:
        self._key = auth.api_key.get_secret_value()
        self._web_origin = auth.web_origin
        self._origins = {auth.web_origin} | (
            {auth.private_origin} if auth.private_origin else set()
        )
        self._private_origin = auth.private_origin
        self._local_hosts = _local_hosts(auth.web_origin)
        self._local_trust = auth.local_trust
        self._secure = auth.secure_cookie
        self._session_seconds = auth.session_days * 86_400

    def _is_local(self, host: str) -> bool:
        return self._local_hosts is not None and bool(self._local_hosts.fullmatch(host))

    def check_mutation(self, request: Request, *, json_body: bool) -> None:
        """Wijzigende browserrequests: alleen vanaf de web- of private origin, met het juiste
        mediatype."""
        origin = request.headers.get("Origin", "")
        scheme, _, host = origin.partition("://")
        if origin not in self._origins and not (scheme == "http" and self._is_local(host)):
            raise HTTPException(
                status_code=403,
                detail=f"AIMM staat dit adres niet toe. Open AIMM op {self._web_origin}.",
            )
        media_type = request.headers.get("Content-Type", "").split(";")[0].strip().lower()
        if json_body and media_type != "application/json":
            raise HTTPException(status_code=415, detail="Verwacht application/json")

    def require(self, request: Request) -> bool:
        """Geeft True terug bij lokale toegang zonder sessie."""
        authorization = request.headers.get("Authorization")
        if authorization is not None:
            scheme, _, key = authorization.partition(" ")
            if scheme.lower() == "bearer" and key_matches(self._key, key):
                return False
            raise _unauthorized()

        local = (
            self._local_trust
            and "X-Forwarded-For" not in request.headers
            and self._is_local(request.headers.get("X-Forwarded-Host", ""))
            and request.headers.get("Sec-Fetch-Site") == "same-origin"
        )
        if not local and not session_token_valid(
            self._key, request.cookies.get(SESSION_COOKIE, ""), now=time.time()
        ):
            raise _unauthorized()
        if request.method not in _SAFE_METHODS:
            has_body = (
                request.headers.get("Content-Length", "0") != "0"
                or "Transfer-Encoding" in request.headers
            )
            self.check_mutation(request, json_body=has_body)
        return local

    def _secure_for(self, request: Request) -> bool:
        """`Secure` op een HTTPS-web-origin en via de private origin."""
        return self._secure or (
            self._private_origin is not None
            and request.headers.get("Origin") == self._private_origin
        )

    def unlock(self, key: str, request: Request, response: Response) -> None:
        if not key_matches(self._key, key):
            raise _unauthorized()
        token = issue_session_token(
            self._key, now=time.time(), lifetime_seconds=self._session_seconds
        )
        response.set_cookie(
            SESSION_COOKIE,
            token,
            max_age=self._session_seconds,
            path=_API_PREFIX,
            secure=self._secure_for(request),
            httponly=True,
            samesite="strict",
        )

    def lock(self, request: Request, response: Response) -> None:
        response.delete_cookie(
            SESSION_COOKIE, path=_API_PREFIX, secure=self._secure_for(request),
            httponly=True, samesite="strict",
        )


class UnlockRequest(BaseModel):
    key: SecretStr


def beveilig(app: FastAPI) -> None:
    auth = AuthSettings(
        api_key=SecretStr(os.environ["AIMM_API_KEY"]),
        web_origin=os.environ["AIMM_WEB_ORIGIN"],
        private_origin=os.getenv("AIMM_PRIVATE_ORIGIN"),
        local_trust=os.getenv("AIMM_LOCAL_TRUST") == "1",
        session_days=int(os.getenv("AIMM_SESSION_DAYS", "30")),
    )
    access = _Access(auth)

    @app.middleware("http")
    async def access_check(request: Request, call_next):
        try:
            if request.url.path == _UNLOCK_PATH:
                access.check_mutation(request, json_body=True)
            elif request.url.path != "/api/gezond":
                request.state.local = access.require(request)
        except HTTPException as error:
            return JSONResponse({"detail": error.detail}, error.status_code, headers=error.headers)
        response = await call_next(request)
        # De voortgang van een gesprek voegt zelf no-transform toe: comprimeren zou haar ophouden.
        response.headers.setdefault("Cache-Control", "no-store")
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, error: RequestValidationError):
        # Toon nooit een ontvangen sleutel in de validatiefout.
        if request.url.path == _UNLOCK_PATH:
            return JSONResponse({"detail": "Ongeldige invoer"}, status_code=422)
        return await request_validation_exception_handler(request, error)

    @app.get("/api/v1/auth/session")
    def session(request: Request):
        return {"local": request.state.local}

    @app.post(_UNLOCK_PATH, status_code=204)
    def unlock(body: UnlockRequest, request: Request, response: Response) -> None:
        access.unlock(body.key.get_secret_value(), request, response)

    @app.post("/api/v1/auth/lock", status_code=204)
    def lock(request: Request, response: Response) -> None:
        access.lock(request, response)
