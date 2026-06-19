"""HTTP client for the GoldenPi API with handshake fallback auth."""

from __future__ import annotations

import os
from typing import Any

import httpx

from .constants import api as API
from .constants import config as CFG


class GoldenPiError(Exception):
    """Raised when the GoldenPi API returns an error response."""

    def __init__(
        self,
        message: str,
        status: int | None = None,
        body: dict | None = None,
    ):
        super().__init__(message)
        self.status = status
        self.body = body or {}


class GoldenPiClient:
    """Async HTTP client for GoldenPi bond APIs."""

    def __init__(
        self,
        base_url: str | None = None,
        client_token: str | None = None,
        depository_id: str | None = None,
        partner_id: str | None = None,
        timeout: float = CFG.DEFAULT_TIMEOUT,
    ):
        self.base_url = (
            base_url
            if base_url is not None
            else os.getenv(CFG.ENV_BASE_URL, CFG.DEFAULT_BASE_URL)
        ).rstrip("/")
        self.static_token = (
            client_token
            if client_token is not None
            else os.getenv(CFG.ENV_CLIENT_TOKEN, "")
        )
        self.depository_id = (
            depository_id
            if depository_id is not None
            else os.getenv(CFG.ENV_DEPOSITORY_ID, CFG.DEFAULT_DEPOSITORY_ID)
        )
        self.partner_id = (
            partner_id
            if partner_id is not None
            else os.getenv(CFG.ENV_PARTNER_ID, CFG.DEFAULT_PARTNER_ID)
        )
        self.timeout = timeout
        self._client: httpx.AsyncClient | None = None
        self._token: str | None = None
        self._tried_static: bool = False
        self._static_failed: bool = False

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None:
            self._client = httpx.AsyncClient(timeout=self.timeout)
        return self._client

    async def close(self) -> None:
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    def _has_static_token(self) -> bool:
        """Return True if a non-empty static token is configured."""
        return bool(self.static_token)

    def _is_auth_error(self, status: int, description: str) -> bool:
        """Heuristically detect token/header failures that handshake can fix."""
        if status in (401, 403):
            return True
        if status == 400:
            desc = description.lower()
            return any(fragment in desc for fragment in API.AUTH_ERROR_FRAGMENTS)
        return False

    async def _get_token(self, prefer_static: bool = True) -> str:
        """Return a usable x-gpi-client-token.

        Args:
            prefer_static: If True and a static token is configured, return it.
                If the static token later fails, call again with ``prefer_static=False``
                to force a handshake guest token.

        Raises:
            RuntimeError: If no token is available and handshake fails.
        """
        if self._token:
            return self._token

        if prefer_static and self._has_static_token() and not self._static_failed:
            self._token = self.static_token
            self._tried_static = True
            return self._token

        self._token = await self._handshake()
        if not self._token:
            raise RuntimeError(
                "GoldenPi auth failed: GOLDENPI_CLIENT_TOKEN is not working and "
                f"POST {API.AUTH_HANDSHAKE_PATH} did not return an {API.AUTH_TOKEN}."
            )
        return self._token

    async def _handshake(self) -> str | None:
        """Call the auth handshake endpoint to obtain a guest token."""
        payload = {
            API.PARTNER_ID: self.partner_id,
            API.PARENT_DOMAIN: "goldenpi.com",
        }
        try:
            response = await self.client.post(
                f"{self.base_url}{API.AUTH_HANDSHAKE_PATH}",
                json=payload,
                headers={API.HEADER_CONTENT_TYPE: API.CONTENT_TYPE_JSON},
            )
            response.raise_for_status()
            data = response.json()
            return data.get(API.DATA, {}).get(API.AUTH_TOKEN)
        except httpx.HTTPError as exc:
            raise RuntimeError(f"GoldenPi handshake request failed: {exc}") from exc

    def _headers(self, token: str) -> dict[str, str]:
        headers: dict[str, str] = {
            API.HEADER_CONTENT_TYPE: API.CONTENT_TYPE_JSON,
            API.HEADER_CLIENT_TOKEN: token,
        }
        # The frontend only sends x-gpi-client-depositoryid on GET requests.
        # Sending it on POST /v0/bonds/list can cause
        # "x-gpi-client-depositoryid header is invalid". Include it only if
        # explicitly requested via GOLDENPI_SEND_DEPOSITORY_HEADER=1.
        if os.getenv(CFG.ENV_SEND_DEPOSITORY_HEADER, "0") == "1":
            headers[API.HEADER_DEPOSITORY_ID] = self.depository_id
        return headers

    async def _request_once(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> httpx.Response:
        token = await self._get_token(prefer_static=not self._tried_static)
        url = f"{self.base_url}{path}"
        return await self.client.request(
            method,
            url,
            json=payload,
            headers=self._headers(token),
        )

    def _parse_error(self, response: httpx.Response) -> tuple[dict[str, Any], str]:
        """Parse a >=400 response into (body, description)."""
        try:
            body = response.json()
            description = (
                body.get(API.DESCRIPTION)
                or body.get(API.TITLE)
                or response.text
            )
        except Exception:
            body = {"raw": response.text}
            description = response.text or f"HTTP {response.status_code}"
        return body, description

    async def _request_with_auth_retry(
        self,
        method: str,
        path: str,
        payload: dict[str, Any] | None = None,
    ) -> httpx.Response:
        """Make a request, falling back from static token to handshake once."""
        response = await self._request_once(method, path, payload)

        if response.status_code >= 400:
            body, description = self._parse_error(response)

            # If we used a static token and got an auth-ish error, try handshake once.
            if self._tried_static and self._is_auth_error(
                response.status_code, description
            ):
                self._token = None
                self._tried_static = False
                self._static_failed = True  # force handshake on next _get_token
                response = await self._request_once(method, path, payload)
                if response.status_code < 400:
                    return response
                body, description = self._parse_error(response)

            raise GoldenPiError(
                f"GoldenPi API error: {description}",
                status=response.status_code,
                body=body,
            )

        return response

    async def post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        """Make an authenticated POST request and return the JSON body.

        If the request fails with an auth/header error and a static token was
        used, the client will automatically handshake for a guest token and
        retry once.
        """
        response = await self._request_with_auth_retry("POST", path, payload)
        return response.json()

    async def list_bonds(
        self,
        filters: dict[str, Any],
        sort_by: dict[str, str],
        limit: int,
        offset: int,
        include_offer_detail: bool = True,
        include_marketing_details: bool = False,
        include_extra_params: list[str] | None = None,
    ) -> dict[str, Any]:
        """Call POST /v0/bonds/list."""
        if include_extra_params is None:
            include_extra_params = [
                "isin",
                "issuerId",
                "lockinMonths",
                "discountPrice",
                "ipoOpenDate",
                "sgbStatus",
                "minLotSize",
            ]

        payload: dict[str, Any] = {
            API.BONDS_LIST_FILTERS: {
                API.FILTERS: filters,
                API.LIMIT: limit,
                API.OFFSET: offset,
                API.INCLUDE_EXTRA_PARAMS: include_extra_params,
                API.SORT_BY: sort_by,
            },
            API.INCLUDE_OFFER_DETAIL: include_offer_detail,
        }
        if include_marketing_details:
            payload[API.INCLUDE_MARKETING_DETAILS] = True

        return await self.post(API.BONDS_LIST_PATH, payload)

    async def search_bonds(
        self,
        search_filter: str,
        sort_by: dict[str, str],
        limit: int,
        offset: int,
    ) -> dict[str, Any]:
        """Call POST /v0/bonds/search."""
        payload = {
            API.SEARCH_FILTER: search_filter,
            API.SORT_BY: sort_by,
            API.LIMIT: limit,
            API.OFFSET: offset,
        }
        return await self.post(API.BONDS_SEARCH_PATH, payload)
