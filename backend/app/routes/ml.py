"""
ML API Routes
Endpoints for community predictions and ML insights
"""
from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict
from datetime import datetime
import logging
import asyncio

from app.services.database import db_service
from app.ml.features import FeatureEngineer
from app.ml.predictor import CommunityPredictor

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/ml", tags=["ml"])

# Global predictor instance (will be trained on first request)
predictor = CommunityPredictor()
_trained = False


TRAINING_STEP_DEFINITIONS = [
    ("fetch_events", "Fetching events data"),
    ("extract_features", "Extracting model features"),
    ("aggregate_zip", "Aggregating ZIP metrics"),
    ("train_model", "Training community predictor"),
]


def _build_step_states() -> List[Dict[str, str]]:
    return [
        {"id": step_id, "label": label, "status": "pending"}
        for step_id, label in TRAINING_STEP_DEFINITIONS
    ]


training_progress: Dict[str, object] = {
    "status": "idle",
    "current_step": None,
    "progress": 0,
    "steps": _build_step_states(),
    "last_error": None,
    "started_at": None,
    "completed_at": None,
}

training_lock = asyncio.Lock()
training_event = asyncio.Event()
training_event.set()


def _reset_training_progress() -> None:
    training_progress.update(
        {
            "status": "idle",
            "current_step": None,
            "progress": 0,
            "steps": _build_step_states(),
            "last_error": None,
            "started_at": None,
            "completed_at": None,
        }
    )


def _recalculate_progress() -> None:
    if training_progress["status"] == "error":
        return

    total_steps = len(training_progress["steps"])
    if total_steps == 0:
        training_progress["progress"] = 0
        return

    completed_steps = sum(1 for step in training_progress["steps"] if step["status"] == "completed")
    in_progress = any(step["status"] == "in_progress" for step in training_progress["steps"])

    if completed_steps == total_steps:
        training_progress["status"] = "completed"
        training_progress["progress"] = 100
        training_progress["current_step"] = None
        if not training_progress["completed_at"]:
            training_progress["completed_at"] = datetime.utcnow().isoformat()
    else:
        training_progress["status"] = "in_progress"
        fractional = completed_steps + (0.5 if in_progress else 0)
        training_progress["progress"] = min(int((fractional / total_steps) * 100), 99)


def _set_step_status(step_index: int, status: str) -> None:
    steps = training_progress["steps"]
    if step_index < 0 or step_index >= len(steps):
        return

    steps[step_index]["status"] = status
    if status == "in_progress":
        training_progress["current_step"] = steps[step_index]["label"]
    _recalculate_progress()


def _mark_training_error(message: str, step_index: Optional[int] = None) -> None:
    current_label: Optional[str] = None
    if step_index is not None and 0 <= step_index < len(training_progress["steps"]):
        training_progress["steps"][step_index]["status"] = "error"
        current_label = training_progress["steps"][step_index]["label"]

    training_progress["status"] = "error"
    training_progress["last_error"] = message
    training_progress["progress"] = min(training_progress.get("progress", 0), 99)
    training_progress["current_step"] = current_label
    training_progress["completed_at"] = datetime.utcnow().isoformat()


_reset_training_progress()


def _get_training_snapshot() -> Dict[str, object]:
    snapshot = {key: value for key, value in training_progress.items() if key != "steps"}
    snapshot["steps"] = [dict(step) for step in training_progress["steps"]]
    snapshot["model_trained"] = _trained
    return snapshot


async def _run_training(force: bool = False) -> None:
    """Run the training pipeline and update progress state"""
    global _trained, predictor

    current_step = -1

    async with training_lock:
        if _trained and not force:
            return

        _reset_training_progress()
        training_progress["status"] = "in_progress"
        training_progress["started_at"] = datetime.utcnow().isoformat()
        training_event.clear()

        try:
            # Step 0: Fetch events data
            current_step = 0
            _set_step_status(current_step, "in_progress")
            await asyncio.sleep(0)
            response = db_service.client.table("events").select("*").execute()
            events = response.data or []
            _set_step_status(current_step, "completed")
            await asyncio.sleep(0)

            if not events:
                message = "No events data available for training"
                logger.warning(message)
                _mark_training_error(message, current_step)
                raise ValueError(message)

            # Step 1: Feature extraction
            current_step = 1
            _set_step_status(current_step, "in_progress")
            await asyncio.sleep(0)
            features_df = FeatureEngineer.extract_features(events)
            _set_step_status(current_step, "completed")
            await asyncio.sleep(0)

            if features_df.empty:
                message = "No feature data available after extraction"
                logger.warning(message)
                _mark_training_error(message, current_step)
                raise ValueError(message)

            # Step 2: Aggregate ZIP metrics
            current_step = 2
            _set_step_status(current_step, "in_progress")
            await asyncio.sleep(0)
            zip_features = FeatureEngineer.aggregate_by_zipcode(features_df)
            _set_step_status(current_step, "completed")
            await asyncio.sleep(0)

            if zip_features.empty:
                message = "No aggregated ZIP features available for training"
                logger.warning(message)
                _mark_training_error(message, current_step)
                raise ValueError(message)

            # Step 3: Train predictor
            current_step = 3
            _set_step_status(current_step, "in_progress")
            await asyncio.sleep(0)
            predictor.train(zip_features)
            _set_step_status(current_step, "completed")
            await asyncio.sleep(0)

            if not predictor.trained:
                message = "Model training did not complete"
                logger.error(message)
                _mark_training_error(message, current_step)
                raise ValueError(message)

            _trained = True
            training_progress["status"] = "completed"
            training_progress["progress"] = 100
            training_progress["current_step"] = None
            training_progress["completed_at"] = datetime.utcnow().isoformat()

            logger.info("ML predictor training completed successfully")

        except Exception as exc:
            _trained = False
            if training_progress["status"] != "error":
                step_index = current_step if current_step >= 0 else None
                _mark_training_error(str(exc), step_index=step_index)
            logger.error(f"Error training ML predictor: {exc}", exc_info=True)
            raise
        finally:
            training_event.set()


async def _background_train(force: bool = False) -> None:
    try:
        await _run_training(force=force)
    except Exception:
        logger.error("Background ML training failed", exc_info=True)


async def ensure_trained(force: bool = False) -> None:
    """Ensure predictor is trained with latest events data"""
    global _trained

    if _trained and not force:
        return

    if training_progress["status"] == "in_progress":
        await training_event.wait()
        if _trained and not force:
            return
        if training_progress["status"] == "error" and not force:
            raise RuntimeError(training_progress.get("last_error") or "Model training failed")

    await _run_training(force=force)


@router.get("/recommendations")
async def get_community_recommendations(
    state: Optional[str] = Query(None, description="Filter by state"),
    limit: int = Query(10, le=50, description="Number of recommendations")
):
    """
    Get top community recommendations based on ML predictions

    Returns prioritized list of ZIP codes to visit next
    """
    try:
        await ensure_trained()

        # Get visited ZIP codes from events
        events_response = db_service.client.table("events").select("zipcode, date").execute()
        visited_zipcodes = [e['zipcode'] for e in events_response.data]

        # Get all potential ZIP codes (from poverty table or generate list)
        # For now, we'll use a sample list - in production, query zip_poverty table
        all_zipcodes = await _get_potential_zipcodes(state)

        # Generate recommendations
        recommendations = predictor.generate_recommendations(
            visited_zipcodes=visited_zipcodes,
            all_zipcodes=all_zipcodes,
            limit=limit
        )

        return {
            "recommendations": recommendations,
            "total_analyzed": len(all_zipcodes),
            "model_trained": _trained
        }

    except Exception as e:
        logger.error(f"Error generating recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/insights")
async def get_demographic_insights():
    """
    Get demographic insights and patterns from events data

    Returns statistical analysis of health risks by demographics
    """
    try:
        await ensure_trained()

        # Get events and extract features
        response = db_service.client.table("events").select("*").execute()
        events = response.data

        features_df = FeatureEngineer.extract_features(events)
        zip_features = FeatureEngineer.aggregate_by_zipcode(features_df)

        # Get insights
        insights = predictor.get_demographic_insights(zip_features)

        return insights

    except Exception as e:
        logger.error(f"Error getting demographic insights: {e}", exc_info=True)
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/predict-impact/{zipcode}")
async def predict_community_impact(zipcode: str):
    """
    Predict health impact metrics for a specific ZIP code

    Returns predicted risk rate, attendance, and priority score
    """
    try:
        await ensure_trained()

        # Get ZIP code data (from poverty table or mock data)
        zip_data = await _get_zipcode_data(zipcode)

        if not zip_data:
            raise HTTPException(status_code=404, detail=f"ZIP code {zipcode} not found")

        # Predict metrics
        predicted_risk_rate = predictor.predict_risk_rate(zip_data)
        predicted_attendance = predictor.predict_attendance(zip_data)

        # Check if already visited
        events_response = db_service.client.table("events").select("date").eq("zipcode", zipcode).execute()
        last_visit = None
        if events_response.data:
            dates = [datetime.fromisoformat(e['date']).date() for e in events_response.data]
            last_visit = max(dates)

        # Calculate priority
        priority_score = predictor.calculate_priority_score(
            zipcode=zipcode,
            predicted_risk_rate=predicted_risk_rate,
            predicted_attendance=predicted_attendance,
            last_visit_date=last_visit,
            poverty_rate=zip_data.get('poverty_rate', 0)
        )

        predicted_high_risk = int((predicted_risk_rate / 100) * predicted_attendance)

        return {
            "zipcode": zipcode,
            "city": zip_data.get('city', 'Unknown'),
            "state": zip_data.get('state', 'Unknown'),
            "predicted_risk_rate": round(predicted_risk_rate, 1),
            "predicted_attendance": predicted_attendance,
            "predicted_high_risk_count": predicted_high_risk,
            "priority_score": round(priority_score, 1),
            "priority_level": predictor._get_priority_level(priority_score),
            "last_visit": last_visit.isoformat() if last_visit else None
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error predicting impact for {zipcode}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/model-stats")
async def get_model_stats():
    """Get ML model statistics and metadata"""
    try:
        await ensure_trained()

        # Get training data stats
        events_response = db_service.client.table("events").select("*").execute()
        events_count = len(events_response.data)

        features_df = FeatureEngineer.extract_features(events_response.data)
        zip_count = len(features_df['zipcode'].unique()) if not features_df.empty else 0

        return {
            "model_trained": _trained,
            "training_events": events_count,
            "unique_zipcodes": zip_count,
            "avg_risk_rate": round(predictor.avg_risk_rate, 1) if _trained else 0,
            "avg_attendance": int(predictor.avg_attendance) if _trained else 0,
            "model_version": "1.0.0",
            "algorithm": "Statistical Pattern Matching"
        }

    except Exception as e:
        logger.error(f"Error getting model stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/retrain")
async def retrain_model():
    """
    Retrain ML model with latest events data

    Use this after adding new events to update predictions
    """
    global _trained

    if training_progress["status"] == "in_progress":
        return {
            "status": "in_progress",
            "message": "Model training already in progress",
            "training_status": _get_training_snapshot(),
        }

    _trained = False

    asyncio.create_task(_background_train(force=True))
    await asyncio.sleep(0)

    return {
        "status": training_progress["status"],
        "message": "Model retraining started",
        "training_status": _get_training_snapshot(),
    }


@router.get("/training-status")
async def get_training_status():
    """Return current training progress"""
    return _get_training_snapshot()


# Helper functions

async def _get_potential_zipcodes(state_filter: Optional[str] = None) -> List[dict]:
    """
    Get list of potential ZIP codes to analyze

    In production, this would query the zip_poverty table
    For now, returns sample TX/LA/GA ZIP codes
    """
    # Sample ZIP codes for demo - in production, query zip_poverty table
    sample_zipcodes = [
        # Dallas area
        {"zipcode": "75201", "city": "Dallas", "state": "TX", "poverty_rate": 25.5, "population": 15000},
        {"zipcode": "75203", "city": "Dallas", "state": "TX", "poverty_rate": 31.2, "population": 18000},
        {"zipcode": "75210", "city": "Dallas", "state": "TX", "poverty_rate": 28.7, "population": 22000},
        {"zipcode": "75216", "city": "Dallas", "state": "TX", "poverty_rate": 35.1, "population": 25000},

        # Houston area
        {"zipcode": "77002", "city": "Houston", "state": "TX", "poverty_rate": 22.3, "population": 12000},
        {"zipcode": "77004", "city": "Houston", "state": "TX", "poverty_rate": 29.8, "population": 20000},
        {"zipcode": "77021", "city": "Houston", "state": "TX", "poverty_rate": 33.4, "population": 28000},

        # Louisiana (2026 expansion)
        {"zipcode": "70112", "city": "New Orleans", "state": "LA", "poverty_rate": 38.2, "population": 16000},
        {"zipcode": "70119", "city": "New Orleans", "state": "LA", "poverty_rate": 32.5, "population": 21000},
        {"zipcode": "70815", "city": "Baton Rouge", "state": "LA", "poverty_rate": 27.9, "population": 19000},

        # Georgia (Atlanta - 2026 expansion)
        {"zipcode": "30303", "city": "Atlanta", "state": "GA", "poverty_rate": 34.6, "population": 17000},
        {"zipcode": "30310", "city": "Atlanta", "state": "GA", "poverty_rate": 36.8, "population": 23000},
        {"zipcode": "30314", "city": "Atlanta", "state": "GA", "poverty_rate": 41.2, "population": 19000},
    ]

    if state_filter:
        sample_zipcodes = [z for z in sample_zipcodes if z['state'] == state_filter]

    return sample_zipcodes


async def _get_zipcode_data(zipcode: str) -> Optional[dict]:
    """Get data for a specific ZIP code"""
    all_zips = await _get_potential_zipcodes()
    predictor.update_dynamic_baselines(all_zips)
    for z in all_zips:
        if z['zipcode'] == zipcode:
            return z
    return None
