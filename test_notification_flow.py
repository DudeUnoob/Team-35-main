#!/usr/bin/env python3
"""
End-to-End Notification Flow Test
Creates a test alert and broadcasts it to all connected frontend clients
"""
import asyncio
import sys
import os

# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()  # Load from root .env file

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from datetime import datetime, timedelta
from app.services.database import db_service
from app.services.notification_manager import get_notification_manager
from app.models import PolicyAlertCreate, AlertType, PolicyCategory


async def create_test_alert():
    """Create a test policy alert and broadcast it"""
    print("=" * 70)
    print("BHA Policy Notification System - End-to-End Test")
    print("=" * 70)
    print()

    # Create a realistic test alert
    test_alert = PolicyAlertCreate(
        type=AlertType.URGENT,
        title="🚨 New Texas Mobile Health Unit Inspection Requirements",
        summary="The Texas Department of State Health Services has announced new annual inspection requirements for all mobile health units operating in the state, effective December 31, 2025.",
        raw_text="DSHS Rule Update: All mobile health screening units must undergo annual safety and equipment inspections starting 2025. This includes vehicle safety, medical equipment calibration, HIPAA compliance verification, and staff certification review.",
        impact="Black Heart Association's mobile unit 'Cardi V' operating in Dallas/Houston must comply. Failure to complete inspection by deadline may result in operation suspension.",
        actions=[
            "Contact DSHS Austin office to schedule inspection appointment",
            "Prepare vehicle maintenance records and equipment calibration logs",
            "Budget $500 for inspection fee and potential equipment updates",
            "Update insurance policy to reflect new compliance requirements",
            "Train staff on new documentation procedures"
        ],
        deadline=(datetime.now() + timedelta(days=89)).date(),  # ~3 months
        category=PolicyCategory.MOBILE_HEALTH_OPS,
        source_url="https://www.dshs.texas.gov/licensing/mobile-health-updates"
    )

    print("📝 Creating test policy alert...")
    print(f"   Type: {test_alert.type.value}")
    print(f"   Title: {test_alert.title}")
    print(f"   Category: {test_alert.category.value}")
    print(f"   Deadline: {test_alert.deadline}")
    print()

    try:
        # Save to database
        created_alert = await db_service.create_alert(test_alert)
        print("✅ Alert saved to database")
        print(f"   Alert ID: {created_alert.id}")
        print()

        # Get notification manager
        notification_manager = get_notification_manager()
        active_connections = notification_manager.get_connection_count()

        print(f"📡 Broadcasting to {active_connections} connected client(s)...")

        # Broadcast to all connected WebSocket clients
        await notification_manager.broadcast_alert({
            "id": created_alert.id,
            "type": created_alert.type.value,
            "title": created_alert.title,
            "summary": created_alert.summary,
            "impact": created_alert.impact,
            "actions": created_alert.actions,
            "category": created_alert.category.value,
            "deadline": created_alert.deadline.isoformat() if created_alert.deadline else None,
            "source_url": created_alert.source_url,
            "handled": created_alert.handled,
            "created_at": created_alert.created_at.isoformat()
        })

        print("✅ Alert broadcast complete!")
        print()

        if active_connections > 0:
            print("🎉 SUCCESS! Frontend clients should now see:")
            print("   1. Toast notification in bottom-right corner")
            print("   2. Notification bell badge updated")
            print("   3. Alert appears in /notifications page")
            print("   4. Beep sound played (URGENT alert)")
        else:
            print("⚠️  No active WebSocket connections detected")
            print("   Make sure the frontend is running and connected")
            print("   Open http://localhost:8080 in your browser")

        print()
        print("=" * 70)
        print("Test Complete!")
        print("=" * 70)

        return created_alert

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return None


async def create_monitor_alert():
    """Create a MONITOR-level test alert"""
    test_alert = PolicyAlertCreate(
        type=AlertType.MONITOR,
        title="📋 Louisiana Proposes New Mobile Health Licensing Framework",
        summary="Louisiana Department of Health is seeking public comment on proposed regulations for mobile health screening units. Comment period ends in 30 days.",
        impact="May affect BHA's planned Louisiana expansion in 2026. Review proposed rules to ensure compliance and submit comments if needed.",
        actions=[
            "Review draft regulations document",
            "Consult with legal team on compliance requirements",
            "Prepare public comment letter if necessary",
            "Monitor progress of regulation approval"
        ],
        deadline=(datetime.now() + timedelta(days=30)).date(),
        category=PolicyCategory.EXPANSION_PLANNING,
        source_url="https://ldh.la.gov/page/mobile-health-proposed-rules"
    )

    created_alert = await db_service.create_alert(test_alert)

    notification_manager = get_notification_manager()
    await notification_manager.broadcast_alert({
        "id": created_alert.id,
        "type": created_alert.type.value,
        "title": created_alert.title,
        "summary": created_alert.summary,
        "impact": created_alert.impact,
        "actions": created_alert.actions,
        "category": created_alert.category.value,
        "deadline": created_alert.deadline.isoformat() if created_alert.deadline else None,
        "source_url": created_alert.source_url,
        "handled": created_alert.handled,
        "created_at": created_alert.created_at.isoformat()
    })

    print("✅ MONITOR alert created and broadcast")
    return created_alert


async def create_fyi_alert():
    """Create an FYI-level test alert"""
    test_alert = PolicyAlertCreate(
        type=AlertType.FYI,
        title="💚 New HRSA Grant Opportunity: Community Heart Health Programs",
        summary="HRSA has announced $15M in funding for community-based cardiovascular screening programs targeting underserved populations. Application deadline: 60 days.",
        impact="Potential funding source for expanding BHA's mobile screening operations. Grant amounts range from $100K-$500K per year for 3 years.",
        actions=[
            "Review grant eligibility criteria and requirements",
            "Gather required data: communities served, screening statistics",
            "Contact HRSA grants office for clarification questions",
            "Coordinate with finance team on budget preparation"
        ],
        deadline=(datetime.now() + timedelta(days=60)).date(),
        category=PolicyCategory.FUNDING_GRANTS,
        source_url="https://www.hrsa.gov/grants/find-funding/community-heart-health"
    )

    created_alert = await db_service.create_alert(test_alert)

    notification_manager = get_notification_manager()
    await notification_manager.broadcast_alert({
        "id": created_alert.id,
        "type": created_alert.type.value,
        "title": created_alert.title,
        "summary": created_alert.summary,
        "impact": created_alert.impact,
        "actions": created_alert.actions,
        "category": created_alert.category.value,
        "deadline": created_alert.deadline.isoformat() if created_alert.deadline else None,
        "source_url": created_alert.source_url,
        "handled": created_alert.handled,
        "created_at": created_alert.created_at.isoformat()
    })

    print("✅ FYI alert created and broadcast")
    return created_alert


async def main():
    """Run all tests"""
    import argparse

    parser = argparse.ArgumentParser(description='Test notification system')
    parser.add_argument('--all', action='store_true', help='Create all 3 alert types')
    parser.add_argument('--urgent', action='store_true', help='Create URGENT alert only')
    parser.add_argument('--monitor', action='store_true', help='Create MONITOR alert only')
    parser.add_argument('--fyi', action='store_true', help='Create FYI alert only')

    args = parser.parse_args()

    if not any([args.all, args.urgent, args.monitor, args.fyi]):
        # Default: create URGENT alert
        await create_test_alert()
    else:
        if args.all or args.urgent:
            await create_test_alert()
            await asyncio.sleep(1)

        if args.all or args.monitor:
            await create_monitor_alert()
            await asyncio.sleep(1)

        if args.all or args.fyi:
            await create_fyi_alert()


if __name__ == "__main__":
    asyncio.run(main())
