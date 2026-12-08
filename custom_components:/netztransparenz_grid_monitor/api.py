from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
import aiohttp

from .const import API_BASE, HEALTH_PATH, TOKEN_URL, TRAFFIC_LIGHT_PATH


class NetztransparenzApiError(Exception):
    pass


class NetztransparenzApi:
    def __init__(self, session: aiohttp.ClientSession, client_id: str, client_secret: str) -> None:
        self._session = session
        self._client_id = client_id
        self._client_secret = client_secret
        self._access_token: str | None = None
        self._token_expires_at: float = 0

    async def _request_token(self, *, basic_auth: bool) -> tuple[int, Any]:
        data = {"grant_type": "client_credentials"}
        kwargs = {}
        if basic_auth:
            # OAuth 2.0 client authentication using HTTP Basic (RFC 6749).
            kwargs["auth"] = aiohttp.BasicAuth(self._client_id, self._client_secret)
        else:
            # Compatibility fallback for IdentityServer deployments accepting
            # credentials in the form body (as some Swagger clients do).
            data["client_id"] = self._client_id
            data["client_secret"] = self._client_secret
        async with self._session.post(
            TOKEN_URL,
            data=data,
            timeout=aiohttp.ClientTimeout(total=20),
            **kwargs,
        ) as response:
            if response.status >= 400:
                # Do not include request headers, request body or credentials.
                return response.status, None
            return response.status, await response.json(content_type=None)

    async def _token(self) -> str:
        now = datetime.now(timezone.utc).timestamp()
        if self._access_token and now < self._token_expires_at - 60:
            return self._access_token
        try:
            status, payload = await self._request_token(basic_auth=True)
            if status in (400, 401):
                status, payload = await self._request_token(basic_auth=False)
            if status >= 400:
                raise NetztransparenzApiError(
                    f"OAuth-Server antwortete mit HTTP {status} (Token-Anforderung abgelehnt)"
                )
        except NetztransparenzApiError:
            raise
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise NetztransparenzApiError(
                f"OAuth-Verbindung fehlgeschlagen ({type(err).__name__})"
            ) from err
        if not isinstance(payload, dict):
            raise NetztransparenzApiError("OAuth-Antwort ist kein JSON-Objekt")
        token = payload.get("access_token")
        if not token:
            error = payload.get("error", "kein access_token")
            raise NetztransparenzApiError(f"OAuth-Antwort enthält kein access_token ({error})")
        self._access_token = str(token)
        self._token_expires_at = now + int(payload.get("expires_in", 3600))
        return self._access_token

    async def _get(self, url: str, authenticated: bool = True) -> Any:
        headers = {}
        if authenticated:
            headers["Authorization"] = f"Bearer {await self._token()}"
        try:
            async with self._session.get(
                url, headers=headers, timeout=aiohttp.ClientTimeout(total=20)
            ) as response:
                if response.status == 401 and authenticated:
                    self._access_token = None
                    headers["Authorization"] = f"Bearer {await self._token()}"
                    async with self._session.get(
                        url, headers=headers, timeout=aiohttp.ClientTimeout(total=20)
                    ) as retry:
                        if retry.status >= 400:
                            raise NetztransparenzApiError(f"API antwortete mit HTTP {retry.status}")
                        return await retry.json(content_type=None)
                if response.status >= 400:
                    raise NetztransparenzApiError(f"API antwortete mit HTTP {response.status}")
                return await response.json(content_type=None)
        except (aiohttp.ClientError, TimeoutError, ValueError) as err:
            raise NetztransparenzApiError(f"API-Abfrage fehlgeschlagen: {err}") from err

    async def async_validate_credentials(self) -> None:
        await self.async_get_traffic_light()


    async def async_get_traffic_light(self) -> dict[str, Any]:
        today = datetime.now(timezone.utc).date()
        date_to = today.isoformat()
        date_from = (today - timedelta(days=1)).isoformat()
    
        url = (
            f"{API_BASE}/data/TrafficLight/"
            f"{date_from}/{date_to}"
        )
    
        payload = await self._get(url)
    
        # Manche API-Antworten kommen als JSON-kodierter Text zurück.
        if isinstance(payload, str):
            import json
            payload = json.loads(payload)
    
        if not isinstance(payload, list) or not payload:
            raise NetztransparenzApiError(
                "NRV-Ampel lieferte keine Daten oder ein unerwartetes Format"
            )

        latest = payload[-1]
    
        if not isinstance(latest, dict) or "Value" not in latest:
            raise NetztransparenzApiError(
                "Unerwartetes Format der NRV-Ampel-Antwort"
            )
    
        return {
            "value": str(latest.get("Value", "UNKNOWN")).upper(),
            "from": latest.get("From"),
            "to": latest.get("To"),
        }

    async def async_get_health(self) -> bool:
        # The documented health endpoint only needs an HTTP health check;
        # its body is not guaranteed to be JSON.
        try:
            async with self._session.get(
                f"{API_BASE}{HEALTH_PATH}",
                timeout=aiohttp.ClientTimeout(total=15),
            ) as response:
                return response.status < 400
        except (aiohttp.ClientError, TimeoutError):
            return False
