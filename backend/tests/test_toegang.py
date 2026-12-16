import pytest
from fastapi import HTTPException, Response
from pydantic import SecretStr, ValidationError
from starlette.requests import Request

from aimm.toegang import AuthSettings, _Access

_LOCAL = "http://127.0.0.1:8504"
_PRIVATE = "https://prive.invalid:8444"


def instellingen(**opties):
    return AuthSettings(api_key=SecretStr("a" * 64), web_origin=_LOCAL, **opties)


def test_lokaal_vertrouwen_geldt_alleen_rechtstreeks():
    headers = [(b"x-forwarded-host", b"127.0.0.1:8504"), (b"sec-fetch-site", b"same-origin")]
    request = Request({"type": "http", "method": "GET", "headers": headers})
    with pytest.raises(HTTPException) as fout:
        _Access(instellingen()).require(request)
    assert fout.value.status_code == 401

    toegang = _Access(instellingen(local_trust=True))
    assert toegang.require(request)
    for host, lokaal in (
        (b"localhost:8504", True), (b"aimm-dev.localhost:8504", True), (b"localhost:8505", False),
        (b"ander.invalid:8504", False), (b"localhost.ander.invalid:8504", False),
        (b"anderlocalhost:8504", False),
    ):
        ander = Request({**request.scope, "headers": [(b"x-forwarded-host", host), headers[1]]})
        if lokaal:
            assert toegang.require(ander)
        else:
            with pytest.raises(HTTPException):
                toegang.require(ander)
    via_proxy = Request({**request.scope, "headers": [*headers, (b"x-forwarded-for", b"192.0.2.1")]})
    with pytest.raises(HTTPException) as fout:
        toegang.require(via_proxy)
    assert fout.value.status_code == 401


def test_private_origin_vergt_https_en_een_veilige_cookie():
    with pytest.raises(ValidationError):
        instellingen(private_origin="http://prive.invalid")

    toegang = _Access(instellingen(private_origin=_PRIVATE))
    request = Request({"type": "http", "headers": [(b"origin", _PRIVATE.encode())]})
    toegang.check_mutation(request, json_body=False)
    response = Response()
    toegang.unlock("a" * 64, request, response)
    assert "Secure" in response.headers["set-cookie"]

    vreemd = Request({"type": "http", "headers": [(b"origin", b"https://ander.invalid")]})
    with pytest.raises(HTTPException) as fout:
        toegang.check_mutation(vreemd, json_body=False)
    assert fout.value.status_code == 403
