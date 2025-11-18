"""
Policy API Routes
Endpoints for policy alerts, research, and source management
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from app.models import (
    PolicyAlert,
    PolicyAlertCreate,
    PolicySource,
    PolicyQueryRequest,
    PolicyQueryResponse,
    AlertType,
    PolicyCategory,
    PovertyHeatmapPoint,
    DemographicSegment,
    DemographicCategory
)
from app.services.database import db_service
from app.services.policy_analyzer import get_policy_analyzer
from app.services.notification_manager import get_notification_manager
from app.scheduler import trigger_manual_scrape
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/policy", tags=["policy"])


@router.get("/alerts", response_model=List[PolicyAlert])
async def get_policy_alerts(
    type: Optional[AlertType] = None,
    handled: Optional[bool] = None,
    category: Optional[PolicyCategory] = None,
    limit: int = Query(100, le=500)
):
    """
    Get policy alerts with optional filters

    - **type**: Filter by alert type (URGENT, MONITOR, FYI)
    - **handled**: Filter by handled status
    - **category**: Filter by policy category
    - **limit**: Maximum number of results (default 100, max 500)
    """
    try:
        alerts = await db_service.get_alerts(
            alert_type=type,
            handled=handled,
            category=category,
            limit=limit
        )
        return alerts
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        raise HTTPException(status_code=500, detail="Error fetching alerts")


@router.get("/alerts/{alert_id}", response_model=PolicyAlert)
async def get_alert_by_id(alert_id: str):
    """Get a specific policy alert by ID"""
    try:
        alerts = await db_service.get_alerts(limit=1)
        alert = next((a for a in alerts if a.id == alert_id), None)
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        return alert
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching alert: {e}")
        raise HTTPException(status_code=500, detail="Error fetching alert")


@router.put("/alerts/{alert_id}/handle", response_model=PolicyAlert)
async def mark_alert_handled(alert_id: str):
    """
    Mark a policy alert as handled
    Used when staff has reviewed and taken action on an alert
    """
    try:
        alert = await db_service.mark_alert_handled(alert_id)

        # Broadcast update to all connected WebSocket clients
        notification_manager = get_notification_manager()
        await notification_manager.send_alert_update(
            alert_id=alert.id,
            update_type="handled",
            data={
                "id": alert.id,
                "handled": alert.handled,
                "updated_at": alert.updated_at.isoformat() if alert.updated_at else None
            }
        )

        return alert
    except Exception as e:
        logger.error(f"Error marking alert as handled: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error updating alert status"
        )


@router.post("/query", response_model=PolicyQueryResponse)
async def research_policy(request: PolicyQueryRequest):
    """
    Policy Research Tool - LLM-powered policy research

    Answers questions like:
    - "What are Louisiana mobile health permit requirements for 2026?"
    - "What grants are available for cardiovascular screening programs?"
    - "What are HIPAA requirements for mobile health units?"

    Returns summarized requirements, costs, timeline, and sources
    """
    try:
        # Use LLM to research the query
        analyzer = get_policy_analyzer()
        research_result = await analyzer.research_policy_query(
            query=request.query,
            category=request.category.value if request.category else None,
            location=request.location
        )

        # Optionally search existing alerts for related policies
        related_alerts = await db_service.get_alerts(
            category=request.category,
            limit=5
        ) if request.category else []

        response = PolicyQueryResponse(
            query=request.query,
            summary=research_result.get("summary", ""),
            requirements=research_result.get("requirements", []),
            estimated_costs=research_result.get("estimated_costs"),
            timeline=research_result.get("timeline"),
            related_policies=related_alerts,
            sources=research_result.get("sources", [])
        )

        return response

    except Exception as e:
        logger.error(f"Error researching policy: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error processing policy research query"
        )


@router.get("/sources", response_model=List[PolicySource])
async def get_policy_sources():
    """
    Get all monitored policy sources
    Shows scraping targets and their status
    """
    try:
        sources = await db_service.get_active_sources()
        return sources
    except Exception as e:
        logger.error(f"Error fetching sources: {e}")
        raise HTTPException(status_code=500, detail="Error fetching sources")


@router.post("/scrape/trigger")
async def trigger_scrape():
    """
    Manually trigger a policy scraping job
    Useful for testing or immediate updates
    """
    try:
        # Run scraping in background
        import asyncio
        asyncio.create_task(trigger_manual_scrape())

        return {
            "status": "success",
            "message": "Policy scraping job triggered"
        }
    except Exception as e:
        logger.error(f"Error triggering scrape: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error triggering scrape job"
        )


@router.get("/stats")
async def get_policy_stats():
    """Get policy monitoring statistics"""
    try:
        all_alerts = await db_service.get_alerts(limit=1000)

        stats = {
            "total_alerts": len(all_alerts),
            "urgent_count": len([a for a in all_alerts if a.type == AlertType.URGENT]),
            "monitor_count": len([a for a in all_alerts if a.type == AlertType.MONITOR]),
            "fyi_count": len([a for a in all_alerts if a.type == AlertType.FYI]),
            "unhandled_count": len([a for a in all_alerts if not a.handled]),
            "by_category": {
                "mobile_health_ops": len([a for a in all_alerts if a.category == PolicyCategory.MOBILE_HEALTH_OPS]),
                "funding_grants": len([a for a in all_alerts if a.category == PolicyCategory.FUNDING_GRANTS]),
                "screening_regulations": len([a for a in all_alerts if a.category == PolicyCategory.SCREENING_REGULATIONS]),
                "expansion_planning": len([a for a in all_alerts if a.category == PolicyCategory.EXPANSION_PLANNING])
            }
        }

        return stats

    except Exception as e:
        logger.error(f"Error fetching stats: {e}")
        raise HTTPException(status_code=500, detail="Error fetching statistics")


@router.get("/heatmap/poverty", response_model=List[PovertyHeatmapPoint])
async def get_poverty_heatmap(
    state: Optional[str] = Query(None, description="Filter by state abbreviation"),
    limit: int = Query(200, le=500, description="Maximum number of ZIPs to return")
):
    """Return high-poverty ZIP code centroids for heatmap overlays"""
    try:
        rows = await db_service.get_poverty_heatmap(state=state, limit=limit)

        points: List[PovertyHeatmapPoint] = []
        for row in rows:
            if row.latitude is None or row.longitude is None or row.poverty_rate is None:
                continue

            points.append(PovertyHeatmapPoint(
                zip_code=row.zip_code,
                latitude=float(row.latitude),
                longitude=float(row.longitude),
                poverty_rate=float(row.poverty_rate),
                population=row.population,
                below_poverty=row.below_poverty,
                state=row.state,
                county=row.county,
                last_refreshed=row.last_refreshed
            ))

        return points

    except Exception as e:
        logger.error(f"Error fetching poverty heatmap: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error fetching poverty heatmap data"
        )


@router.get("/demographics", response_model=List[DemographicSegment])
async def get_demographic_segments(
    category: Optional[DemographicCategory] = Query(
        None,
        description="Filter by demographic category"
    ),
    limit: int = Query(100, le=500, description="Maximum number of segments to return")
):
    """Return demographic segments for analytics dashboards"""
    try:
        segments = await db_service.get_demographic_segments(
            category=category,
            limit=limit
        )
        return segments
    except Exception as e:
        logger.error(f"Error fetching demographic segments: {e}")
        raise HTTPException(
            status_code=500,
            detail="Error fetching demographic segments"
        )
