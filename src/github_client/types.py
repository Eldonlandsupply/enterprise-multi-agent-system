from typing import Any, Literal, TypedDict


class User(TypedDict, total=False):
    login: str
    id: int
    url: str


class Repository(TypedDict, total=False):
    id: int
    name: str
    full_name: str
    private: bool
    owner: User
    html_url: str
    description: str | None


class ErrorResponse(TypedDict, total=False):
    message: str
    documentation_url: str | None
    errors: list[Any] | None


HttpMethod = Literal["GET", "POST", "PUT", "PATCH", "DELETE"]

Payload = dict[str, Any]
Headers = dict[str, str]
JSONValue = Any
