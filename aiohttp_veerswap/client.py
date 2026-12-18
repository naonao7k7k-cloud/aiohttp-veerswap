"""Async aiohttp client for VeerSwap's public read-only catalog API."""

from __future__ import annotations

import re
from typing import Any, Optional

import aiohttp

DEFAULT_CATALOG_URL = "https://veerswap.com/api/v1/catalog"

_PATTERNS = {
    "ETH": re.compile(r"^0x[a-fA-F0-9]{40}$"),
    "BSC": re.compile(r"^0x[a-fA-F0-9]{40}$"),
    "ARB": re.compile(r"^0x[a-fA-F0-9]{40}$"),
    "BASE": re.compile(r"^0x[a-fA-F0-9]{40}$"),
    "OP": re.compile(r"^0x[a-fA-F0-9]{40}$"),
    "BTC": re.compile(r"^(bc1[ac-hj-np-z02-9]{11,71}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})$"),
    "SOL": re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$"),
    "TRX": re.compile(r"^T[1-9A-HJ-NP-Za-km-z]{33}$"),
    "XRP": re.compile(r"^r[1-9A-HJ-NP-Za-km-z]{24,34}$"),
    "XLM": re.compile(r"^G[A-Z2-7]{55}$"),
    "TON": re.compile(r"^(EQ|UQ)[A-Za-z0-9_-]{46}$"),
}

_MEMO_NETWORKS = frozenset({"XRP", "XLM", "TON", "ATOM", "EOS", "HBAR"})


def requires_memo(network: str) -> bool:
    """Return True if the network commonly requires a destination tag or memo."""
    return network.strip().upper() in _MEMO_NETWORKS


def validate_address(address: str, network: str) -> bool:
    """Validate basic format of a blockchain address for a given network."""
    pattern = _PATTERNS.get(network.strip().upper())
    if pattern is None:
        return False
    return bool(pattern.match(address.strip()))


class VeerSwapCatalogClient:
    """Zero-auth async client for VeerSwap's cached read-only catalog endpoint.

    OpenAPI 3.1 spec: https://veerswap.com/openapi.json
    """

    def __init__(
        self,
        session: Optional[aiohttp.ClientSession] = None,
        catalog_url: str = DEFAULT_CATALOG_URL,
        timeout: float = 15.0,
    ) -> None:
        self._external_session = session is not None
        self._session = session
        self._catalog_url = catalog_url
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    async def __aenter__(self) -> "VeerSwapCatalogClient":
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=self._timeout)
        return self

    async def __aexit__(self, *exc: Any) -> None:
        if not self._external_session and self._session is not None:
            await self._session.close()
            self._session = None

    async def get_catalog(self) -> dict[str, Any]:
        """Fetch supported chains and assets from GET /api/v1/catalog."""
        if self._session is None:
            raise RuntimeError("Use 'async with VeerSwapCatalogClient()' or pass an aiohttp.ClientSession.")
        async with self._session.get(self._catalog_url) as resp:
            resp.raise_for_status()
            return await resp.json()
