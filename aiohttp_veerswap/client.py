from __future__ import annotations
import re
from typing import Any, Optional
import aiohttp

DEFAULT_CATALOG_URL = "https://veerswap.com/api/v1/catalog"
_PATTERNS = {
    "ETH": re.compile(r"^0x[a-fA-F0-9]{40}$"),
    "BTC": re.compile(r"^(bc1[ac-hj-np-z02-9]{11,71}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})$"),
    "SOL": re.compile(r"^[1-9A-HJ-NP-Za-km-z]{32,44}$"),
    "TRX": re.compile(r"^T[1-9A-HJ-NP-Za-km-z]{33}$"),
    "XRP": re.compile(r"^r[1-9A-HJ-NP-Za-km-z]{24,34}$"),
    "XLM": re.compile(r"^G[A-Z2-7]{55}$"),
    "TON": re.compile(r"^(EQ|UQ)[A-Za-z0-9_-]{46}$"),
}
_MEMO_NETWORKS = frozenset({"XRP", "XLM", "TON", "ATOM", "EOS", "HBAR"})

def requires_memo(network: str) -> bool:
    return network.strip().upper() in _MEMO_NETWORKS

def validate_address(address: str, network: str) -> bool:
    p = _PATTERNS.get(network.strip().upper())
    return bool(p and p.match(address.strip()))

class VeerSwapCatalogClient:
    def __init__(self, session: Optional[aiohttp.ClientSession] = None, catalog_url: str = DEFAULT_CATALOG_URL, timeout: float = 15.0) -> None:
        self._external = session is not None
        self._session = session
        self._url = catalog_url
        self._timeout = aiohttp.ClientTimeout(total=timeout)
    async def __aenter__(self) -> "VeerSwapCatalogClient":
        if self._session is None:
            self._session = aiohttp.ClientSession(timeout=self._timeout)
        return self
    async def __aexit__(self, *exc: Any) -> None:
        if not self._external and self._session is not None:
            await self._session.close()
            self._session = None
    async def get_catalog(self) -> dict[str, Any]:
        async with self._session.get(self._url) as resp:
            resp.raise_for_status()
            return await resp.json()
