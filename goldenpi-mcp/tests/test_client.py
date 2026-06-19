import httpx
import pytest
import respx

from goldenpi_mcp.client import GoldenPiClient, GoldenPiError
from goldenpi_mcp.constants.config import DEFAULT_BASE_URL


@pytest.fixture(autouse=True)
def clear_depository_env(monkeypatch):
    monkeypatch.delenv("GOLDENPI_SEND_DEPOSITORY_HEADER", raising=False)


@respx.mock
async def test_static_token_success():
    client = GoldenPiClient(client_token="static-token")

    route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/list").mock(
        return_value=httpx.Response(
            200,
            json={
                "meta": {"status": "success"},
                "data": {"instList": [], "totalCount": 0, "filteredCount": 0},
            },
        )
    )

    response = await client.list_bonds(
        filters={"assetClass": ["NCD"]},
        sort_by={"key": "ytmc", "type": "desc"},
        limit=10,
        offset=1,
    )
    assert response["data"]["instList"] == []
    assert route.called
    request = route.calls.last.request
    assert request.headers["x-gpi-client-token"] == "static-token"
    # Depository header is NOT sent on POST by default (frontend behavior).
    assert "x-gpi-client-depositoryid" not in request.headers


@respx.mock
async def test_handshake_fallback_when_no_static_token():
    client = GoldenPiClient(client_token="")

    handshake = respx.post(f"{DEFAULT_BASE_URL}/v0/auth/handshake").mock(
        return_value=httpx.Response(
            200,
            json={"meta": {"status": "success"}, "data": {"authToken": "guest-token"}},
        )
    )
    list_route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/list").mock(
        return_value=httpx.Response(
            200,
            json={
                "meta": {"status": "success"},
                "data": {"instList": [], "totalCount": 0, "filteredCount": 0},
            },
        )
    )

    response = await client.list_bonds(
        filters={"assetClass": ["NCD"]},
        sort_by={"key": "ytmc", "type": "desc"},
        limit=10,
        offset=1,
    )
    assert response["data"]["instList"] == []
    assert handshake.called
    assert list_route.called
    request = list_route.calls.last.request
    assert request.headers["x-gpi-client-token"] == "guest-token"


@respx.mock
async def test_handshake_fail_fast():
    client = GoldenPiClient(client_token="")

    respx.post(f"{DEFAULT_BASE_URL}/v0/auth/handshake").mock(
        return_value=httpx.Response(200, json={"meta": {"status": "success"}, "data": {}})
    )

    with pytest.raises(RuntimeError, match="GoldenPi auth failed"):
        await client.list_bonds(
            filters={"assetClass": ["NCD"]},
            sort_by={"key": "ytmc", "type": "desc"},
            limit=10,
            offset=1,
        )


@respx.mock
async def test_api_error_parsing():
    client = GoldenPiClient(client_token="static-token")

    respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/list").mock(
        return_value=httpx.Response(
            400,
            json={
                "title": "Bad Request",
                "status": 400,
                "description": "Invalid filter value",
                "errors": ["ratingIndex"],
            },
        )
    )

    with pytest.raises(GoldenPiError) as exc_info:
        await client.list_bonds(
            filters={"assetClass": ["NCD"]},
            sort_by={"key": "ytmc", "type": "desc"},
            limit=10,
            offset=1,
        )

    assert exc_info.value.status == 400
    assert "Invalid filter value" in str(exc_info.value)


@respx.mock
async def test_depository_header_opt_in(monkeypatch):
    monkeypatch.setenv("GOLDENPI_SEND_DEPOSITORY_HEADER", "1")
    client = GoldenPiClient(client_token="static-token")

    route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/list").mock(
        return_value=httpx.Response(
            200,
            json={
                "meta": {"status": "success"},
                "data": {"instList": [], "totalCount": 0, "filteredCount": 0},
            },
        )
    )

    await client.list_bonds(
        filters={"assetClass": ["NCD"]},
        sort_by={"key": "ytmc", "type": "desc"},
        limit=10,
        offset=1,
    )
    request = route.calls.last.request
    assert request.headers["x-gpi-client-depositoryid"] == "GoldenPi"


@respx.mock
async def test_static_token_retry_with_handshake():
    client = GoldenPiClient(client_token="bad-static-token")

    handshake = respx.post(f"{DEFAULT_BASE_URL}/v0/auth/handshake").mock(
        return_value=httpx.Response(
            200,
            json={"meta": {"status": "success"}, "data": {"authToken": "guest-token"}},
        )
    )

    # First call with static token fails; second call with guest token succeeds.
    list_route = respx.post(f"{DEFAULT_BASE_URL}/v0/bonds/list").mock(
        side_effect=[
            httpx.Response(
                400,
                json={
                    "title": "Bad Request",
                    "status": 400,
                    "description": "x-gpi-client-depositoryid header is invalid",
                },
            ),
            httpx.Response(
                200,
                json={
                    "meta": {"status": "success"},
                    "data": {"instList": [], "totalCount": 0, "filteredCount": 0},
                },
            ),
        ]
    )

    response = await client.list_bonds(
        filters={"assetClass": ["NCD"]},
        sort_by={"key": "ytmc", "type": "desc"},
        limit=10,
        offset=1,
    )
    assert response["data"]["instList"] == []
    assert handshake.called
    assert list_route.call_count == 2
    second_request = list_route.calls[1].request
    assert second_request.headers["x-gpi-client-token"] == "guest-token"
