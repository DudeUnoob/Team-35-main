"""Pydantic models for BHA Policy Monitoring"""
from typing import List, Optional
from datetime import datetime, date
from pydantic import BaseModel, Field
from enum import Enum


class AlertType(str, Enum):
    """Alert urgency types"""
    URGENT = "URGENT"
    MONITOR = "MONITOR"
    FYI = "FYI"


class PolicyCategory(str, Enum):
    """Policy categories aligned with BHA operations"""
    MOBILE_HEALTH_OPS = "mobile_health_ops"
    FUNDING_GRANTS = "funding_grants"
    SCREENING_REGULATIONS = "screening_regulations"
    EXPANSION_PLANNING = "expansion_planning"


class SourceType(str, Enum):
    """Policy source types"""
    WEB_SCRAPE = "web_scrape"
    API = "api"
    RSS_FEED = "rss_feed"


class PolicyAlert(BaseModel):
    """Policy alert model"""
    id: Optional[str] = None
    type: AlertType
    title: str
    summary: str
    raw_text: Optional[str] = None
    impact: Optional[str] = None
    actions: List[str] = Field(default_factory=list)
    deadline: Optional[date] = None
    category: PolicyCategory
    source_url: Optional[str] = None
    handled: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PolicyAlertCreate(BaseModel):
    """Model for creating new policy alerts"""
    type: AlertType
    title: str
    summary: str
    raw_text: Optional[str] = None
    impact: Optional[str] = None
    actions: List[str] = Field(default_factory=list)
    deadline: Optional[date] = None
    category: PolicyCategory
    source_url: Optional[str] = None


class PolicySource(BaseModel):
    """Policy source model"""
    id: Optional[str] = None
    name: str
    url: str
    source_type: SourceType
    category: PolicyCategory
    active: bool = True
    last_scraped_at: Optional[datetime] = None
    last_scrape_status: Optional[str] = None
    scrape_config: dict = Field(default_factory=dict)
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PolicyHistory(BaseModel):
    """Policy history model for change detection"""
    id: Optional[str] = None
    source_id: str
    content_hash: str
    raw_content: str
    scraped_at: Optional[datetime] = None
    metadata: dict = Field(default_factory=dict)

    class Config:
        from_attributes = True


class PolicyQueryRequest(BaseModel):
    """Request model for policy research queries"""
    query: str
    category: Optional[PolicyCategory] = None
    location: Optional[str] = None


class PolicyQueryResponse(BaseModel):
    """Response model for policy research queries"""
    query: str
    summary: str
    requirements: List[str] = Field(default_factory=list)
    estimated_costs: Optional[str] = None
    timeline: Optional[str] = None
    related_policies: List[PolicyAlert] = Field(default_factory=list)
    sources: List[str] = Field(default_factory=list)


class ZipPoverty(BaseModel):
    """Poverty dataset row for ZIP heatmap"""
    id: Optional[str] = None
    zip_code: str
    state: Optional[str] = None
    county: Optional[str] = None
    poverty_rate: Optional[float] = None
    below_poverty: Optional[int] = None
    population: Optional[int] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    data_source: Optional[str] = None
    last_refreshed: Optional[date] = None

    class Config:
        from_attributes = True


class PovertyHeatmapPoint(BaseModel):
    """Heatmap-friendly payload"""
    zip_code: str
    latitude: float
    longitude: float
    poverty_rate: float
    population: Optional[int] = None
    below_poverty: Optional[int] = None
    state: Optional[str] = None
    county: Optional[str] = None
    last_refreshed: Optional[date] = None


class DemographicCategory(str, Enum):
    """Categories for demographic segmentation"""
    AGE_RANGE = "age_range"
    INSURANCE_STATUS = "insurance_status"
    GEOGRAPHY = "geography"
    GENDER = "gender"
    RACE_ETHNICITY = "race_ethnicity"


class DemographicSegment(BaseModel):
    """Aggregated demographic segment"""
    id: Optional[str] = None
    category: DemographicCategory
    label: str
    count: Optional[int] = 0
    percentage: Optional[float] = None
    metadata: dict = Field(default_factory=dict)
    geography: dict = Field(default_factory=dict)
    updated_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DiscoveredLink(BaseModel):
    """Model for AI-discovered relevant links"""
    id: Optional[str] = None
    source_id: str
    url: str
    link_text: Optional[str] = None
    link_context: Optional[str] = None
    relevance_score: Optional[str] = None  # urgent, high, medium, low
    relevance_reason: Optional[str] = None
    last_scraped_at: Optional[datetime] = None
    content_hash: Optional[str] = None
    is_active: bool = True
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DiscoveredLinkCreate(BaseModel):
    """Model for creating discovered links"""
    source_id: str
    url: str
    link_text: Optional[str] = None
    link_context: Optional[str] = None
    relevance_score: str
    relevance_reason: str
