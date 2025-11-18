"""
Supabase database service for BHA Policy Monitoring
Handles all database operations using Supabase client
"""
from typing import List, Optional, Dict, Any
from datetime import datetime
import hashlib
import logging

from supabase import create_client, Client

from app.config import get_settings
from app.models import (
    PolicyAlert,
    PolicyAlertCreate,
    PolicySource,
    PolicyHistory,
    AlertType,
    PolicyCategory,
    ZipPoverty,
    DemographicSegment,
    DemographicCategory
)

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service for interacting with Supabase database"""

    def __init__(self):
        settings = get_settings()
        self.client: Client = create_client(
            settings.supabase_url,
            settings.supabase_key
        )

    # ------------------------------------------------------------------
    # Policy Alerts Operations
    # ------------------------------------------------------------------
    async def create_alert(self, alert: PolicyAlertCreate) -> PolicyAlert:
        """Create a new policy alert"""
        try:
            data = alert.model_dump(exclude_none=True)
            data["type"] = data["type"].value
            data["category"] = data["category"].value

            response = self.client.table("policy_alerts").insert(data).execute()
            return PolicyAlert(**response.data[0])
        except Exception as exc:
            logger.error("Error creating alert: %s", exc)
            raise

    async def get_alerts(
        self,
        alert_type: Optional[AlertType] = None,
        handled: Optional[bool] = None,
        category: Optional[PolicyCategory] = None,
        limit: int = 100
    ) -> List[PolicyAlert]:
        """Get policy alerts with optional filters"""
        try:
            query = self.client.table("policy_alerts").select("*")

            if alert_type:
                query = query.eq("type", alert_type.value)
            if handled is not None:
                query = query.eq("handled", handled)
            if category:
                query = query.eq("category", category.value)

            response = query.order("created_at", desc=True).limit(limit).execute()
            return [PolicyAlert(**item) for item in response.data]
        except Exception as exc:
            logger.error("Error getting alerts: %s", exc)
            raise

    async def mark_alert_handled(self, alert_id: str) -> PolicyAlert:
        """Mark an alert as handled"""
        try:
            response = (
                self.client.table("policy_alerts")
                .update({"handled": True})
                .eq("id", alert_id)
                .execute()
            )
            return PolicyAlert(**response.data[0])
        except Exception as exc:
            logger.error("Error marking alert as handled: %s", exc)
            raise

    # ------------------------------------------------------------------
    # Policy Sources Operations
    # ------------------------------------------------------------------
    async def get_active_sources(self) -> List[PolicySource]:
        """Get all active policy sources for scraping"""
        try:
            response = (
                self.client.table("policy_sources")
                .select("*")
                .eq("active", True)
                .execute()
            )
            return [PolicySource(**item) for item in response.data]
        except Exception as exc:
            logger.error("Error getting active sources: %s", exc)
            raise

    async def update_source_scrape_status(
        self,
        source_id: str,
        status: str,
        last_scraped_at: datetime
    ) -> None:
        """Update source scrape status after scraping"""
        try:
            self.client.table("policy_sources").update({
                "last_scrape_status": status,
                "last_scraped_at": last_scraped_at.isoformat()
            }).eq("id", source_id).execute()
        except Exception as exc:
            logger.error("Error updating source status: %s", exc)
            raise

    # ------------------------------------------------------------------
    # Policy History Operations
    # ------------------------------------------------------------------
    async def save_scraped_content(
        self,
        source_id: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None
    ) -> PolicyHistory:
        """Save scraped content to history for change detection"""
        try:
            content_hash = hashlib.sha256(content.encode()).hexdigest()
            data = {
                "source_id": source_id,
                "content_hash": content_hash,
                "raw_content": content,
                "metadata": metadata or {}
            }

            response = self.client.table("policy_history").insert(data).execute()
            return PolicyHistory(**response.data[0])
        except Exception as exc:
            logger.error("Error saving scraped content: %s", exc)
            raise

    async def get_latest_content(self, source_id: str) -> Optional[PolicyHistory]:
        """Get the most recent scraped content for a source"""
        try:
            response = (
                self.client.table("policy_history")
                .select("*")
                .eq("source_id", source_id)
                .order("scraped_at", desc=True)
                .limit(1)
                .execute()
            )
            if response.data:
                return PolicyHistory(**response.data[0])
            return None
        except Exception as exc:
            logger.error("Error getting latest content: %s", exc)
            raise

    async def content_has_changed(self, source_id: str, new_content: str) -> bool:
        """Check if content has changed since last scrape"""
        latest = await self.get_latest_content(source_id)
        if not latest:
            return True  # First time scraping

        new_hash = hashlib.sha256(new_content.encode()).hexdigest()
        return new_hash != latest.content_hash

    # ------------------------------------------------------------------
    # Discovered Links Operations
    # ------------------------------------------------------------------
    async def save_discovered_link(
        self,
        source_id: str,
        url: str,
        link_text: Optional[str],
        link_context: Optional[str],
        relevance_score: str,
        relevance_reason: str
    ) -> None:
        """Save or update a discovered link"""
        try:
            data = {
                "source_id": source_id,
                "url": url,
                "link_text": link_text,
                "link_context": link_context,
                "relevance_score": relevance_score,
                "relevance_reason": relevance_reason,
            }

            self.client.table("policy_discovered_links").upsert(
                data,
                on_conflict="source_id,url"
            ).execute()
        except Exception as exc:
            logger.error("Error saving discovered link: %s", exc)
            raise

    async def get_discovered_links(
        self,
        source_id: str,
        active_only: bool = True
    ) -> List[Dict[str, Any]]:
        """Get discovered links for a source"""
        try:
            query = (
                self.client.table("policy_discovered_links")
                .select("*")
                .eq("source_id", source_id)
            )

            if active_only:
                query = query.eq("is_active", True)

            response = query.order("relevance_score").execute()
            return response.data
        except Exception as exc:
            logger.error("Error getting discovered links: %s", exc)
            raise

    async def update_link_scrape_status(
        self,
        link_id: str,
        content_hash: str,
        scraped_at: datetime
    ) -> None:
        """Update link after scraping"""
        try:
            self.client.table("policy_discovered_links").update({
                "content_hash": content_hash,
                "last_scraped_at": scraped_at.isoformat()
            }).eq("id", link_id).execute()
        except Exception as exc:
            logger.error("Error updating link scrape status: %s", exc)
            raise

    # ------------------------------------------------------------------
    # Poverty heatmap + demographics
    # ------------------------------------------------------------------
    async def get_poverty_heatmap(
        self,
        state: Optional[str] = None,
        limit: int = 200
    ) -> List[ZipPoverty]:
        """Fetch highest-poverty ZIP codes for heatmap visualization"""
        try:
            query = self.client.table("zip_poverty").select("*")

            if state:
                query = query.eq("state", state)

            response = (
                query
                .order("poverty_rate", desc=True)
                .limit(limit)
                .execute()
            )

            return [ZipPoverty(**item) for item in response.data]
        except Exception as exc:
            logger.error("Error fetching poverty heatmap data: %s", exc)
            raise

    async def get_demographic_segments(
        self,
        category: Optional[DemographicCategory] = None,
        limit: int = 100
    ) -> List[DemographicSegment]:
        """Fetch demographic segments for analytics"""
        try:
            query = self.client.table("demographic_segments").select("*")

            if category:
                query = query.eq("category", category.value)

            response = (
                query
                .order("percentage", desc=True, nulls_last=True)
                .limit(limit)
                .execute()
            )

            return [DemographicSegment(**item) for item in response.data]
        except Exception as exc:
            logger.error("Error fetching demographic segments: %s", exc)
            raise

    # Poverty Heatmap Operations
    async def get_poverty_heatmap(
        self,
        state: Optional[str] = None,
        limit: int = 200
    ) -> List:
        """
        Get high-poverty ZIP code data for heatmap visualization

        Args:
            state: Optional state filter (e.g., "TX", "LA", "GA")
            limit: Maximum number of ZIP codes to return

        Returns:
            List of ZIP poverty records with lat/long coordinates
        """
        try:
            query = self.client.table("zip_poverty").select("*")

            # Filter by state if provided
            if state:
                query = query.eq("state", state.upper())

            # Only return ZIPs with valid coordinates and poverty data
            query = (
                query.not_.is_("latitude", "null")
                .not_.is_("longitude", "null")
                .not_.is_("poverty_rate", "null")
            )

            # Order by poverty rate (highest first) and limit results
            response = query.order("poverty_rate", desc=True).limit(limit).execute()

            return response.data

        except Exception as e:
            logger.error(f"Error getting poverty heatmap data: {e}")
            raise


# Singleton instance
db_service = DatabaseService()

