import httpx
from bs4 import BeautifulSoup
from fastapi import HTTPException, status
from cachetools import TTLCache
from typing import List, Optional
import logging

logger = logging.getLogger(__name__)

class UrjaPortalClient:
    """
    Session-aware client for interacting with the legacy Urja Meter Ops portal.
    Handles login, cookie preservation, and HTML/JSON response parsing.
    """
    def __init__(self, base_url: str, username: str, password: str):
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.password = password
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            timeout=10.0,
            follow_redirects=True
        )
        # Short cache (5 mins) for meter details to reduce redundant portal load
        self.cache = TTLCache(maxsize=500, ttl=300)
        self.is_authenticated = False

    async def authenticate(self):
        """Establishes session with the portal."""
        try:
            # Step 1: Fetch login page to capture any CSRF tokens if required
            resp = await self.client.get("/login")
            soup = BeautifulSoup(resp.text, "html.parser")
            csrf_token = soup.find("input", {"name": "csrf_token"})
            
            payload = {
                "username": self.username,
                "password": self.password,
            }
            if csrf_token:
                payload["csrf_token"] = csrf_token.get("value", "")

            # Step 2: Post credentials
            login_resp = await self.client.post("/login", data=payload)
            
            if login_resp.status_code != 200 or "login" in str(login_resp.url):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Failed to authenticate with upstream Urja Portal."
                )
            
            self.is_authenticated = True
            logger.info("Successfully authenticated with Urja Meter Ops portal.")
        except Exception as e:
            logger.error(f"Authentication error: {e}")
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail=f"Upstream authentication error: {str(e)}"
            )

    async def _ensure_auth(self):
        if not self.is_authenticated:
            await self.authenticate()

    async def get_meter(self, meter_id: str) -> dict:
        """Retrieves and parses meter details."""
        if meter_id in self.cache:
            return self.cache[meter_id]

        await self._ensure_auth()
        
        # Endpoint path based on typical URL structure found during discovery
        res = await self.client.get(f"/meters/{meter_id}")
        
        if res.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Meter '{meter_id}' not found.")
        
        if res.status_code != 200:
            raise HTTPException(status_code=502, detail="Error fetching data from upstream portal.")

        # Parse HTML table/details if JSON isn't returned
        soup = BeautifulSoup(res.text, "html.parser")
        
        # Example extraction logic (adapt selectors based on inspect step)
        meter_data = {
            "meter_id": meter_id,
            "serial_number": self._extract_text(soup, "#serial-no") or meter_id,
            "status": self._extract_text(soup, ".status-badge") or "Unknown",
            "location": self._extract_text(soup, "#location-val"),
            "network_node_id": self._extract_text(soup, "#node-link"),
        }
        
        self.cache[meter_id] = meter_data
        return meter_data

    async def get_consumption(self, meter_id: str) -> dict:
        """Retrieves meter consumption history."""
        await self._ensure_auth()
        res = await self.client.get(f"/meters/{meter_id}/consumption")
        
        if res.status_code != 200:
            raise HTTPException(status_code=502, detail="Failed to fetch consumption data.")

        soup = BeautifulSoup(res.text, "html.parser")
        records = []
        
        # Example table parser logic
        rows = soup.select("table.consumption-table tbody tr")
        for row in rows:
            cols = row.find_all("td")
            if len(cols) >= 2:
                records.append({
                    "timestamp": cols[0].get_text(strip=True),
                    "kwh_consumed": float(cols[1].get_text(strip=True) or 0.0)
                })

        return {
            "meter_id": meter_id,
            "unit": "kWh",
            "records": records
        }

    @staticmethod
    def _extract_text(soup: BeautifulSoup, selector: str) -> Optional[str]:
        el = soup.select_one(selector)
        return el.get_text(strip=True) if el else None

    async def close(self):
        await self.client.aclose()