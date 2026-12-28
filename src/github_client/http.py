import json
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass


class Timeout(Exception):
    """Raised when a request exceeds the allotted timeout."""


class ConnectionError(Exception):
    """Raised when a network connection cannot be established."""


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Never forward a GitHub bearer token across a redirect.
        return None


_OPENER = urllib.request.build_opener(_NoRedirectHandler())


def _require_https_url(url: str) -> str:
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme != "https" or not parsed.netloc or parsed.username or parsed.password:
        raise ConnectionError("GitHub API requests must use an HTTPS URL")
    return url


@dataclass
class Response:
    status_code: int
    reason: str
    content: bytes
    headers: dict[str, str]

    def json(self) -> object:
        return json.loads(self.content.decode() or "{}")

    @property
    def text(self) -> str:
        return self.content.decode()


class Session:
    def request(
        self,
        *,
        method: str,
        url: str,
        params: dict[str, object] | None = None,
        json: dict[str, object] | None = None,
        headers: dict[str, str] | None = None,
        timeout: float | None = None,
    ) -> Response:
        headers = headers or {}
        full_url = _require_https_url(self._prepare_url(url, params))
        data = self._prepare_body(json, headers)
        request = urllib.request.Request(
            full_url, data=data, headers=headers, method=method
        )
        try:
            with _OPENER.open(request, timeout=timeout) as resp:
                return Response(
                    status_code=resp.status,
                    reason=resp.reason or "",
                    content=resp.read(),
                    headers=dict(resp.headers),
                )
        except urllib.error.HTTPError as exc:
            return Response(
                status_code=exc.code,
                reason=exc.reason or "",
                content=exc.read(),
                headers=dict(exc.headers or {}),
            )
        except TimeoutError as exc:
            raise Timeout(str(exc)) from exc
        except urllib.error.URLError as exc:
            raise ConnectionError(str(exc)) from exc

    @staticmethod
    def _prepare_url(url: str, params: dict[str, object] | None) -> str:
        if not params:
            return url
        return f"{url}?{urllib.parse.urlencode(params, doseq=True)}"

    @staticmethod
    def _prepare_body(
        json_body: dict[str, object] | None, headers: dict[str, str]
    ) -> bytes | None:
        if json_body is None:
            return None
        headers.setdefault("Content-Type", "application/json")
        return json.dumps(json_body).encode()
