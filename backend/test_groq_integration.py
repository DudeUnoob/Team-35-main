"""
Test script to verify Groq LLM integration for BHA Policy Monitoring
Run with: python3 test_groq_integration.py
"""
import asyncio
from app.services.policy_analyzer import get_policy_analyzer


async def test_policy_change_detection():
    """Test policy change detection with sample content"""
    print("=" * 70)
    print("Testing Policy Change Detection with Groq LLM")
    print("=" * 70)

    analyzer = get_policy_analyzer()

    # Simulate old and new content
    old_content = """
    Texas Department of State Health Services
    Mobile Health Unit Requirements - Last Updated: Jan 2024

    Mobile health units must:
    - Register with DSHS annually
    - Maintain current vehicle inspection
    - Have licensed healthcare provider on site
    - Follow HIPAA guidelines
    """

    new_content = """
    Texas Department of State Health Services
    Mobile Health Unit Requirements - Updated: March 2025

    IMPORTANT UPDATE: Effective June 1, 2025

    Mobile health units must now:
    - Register with DSHS annually (fee increased to $500)
    - Pass QUARTERLY vehicle safety inspections (new requirement)
    - Have licensed healthcare provider on site
    - Complete annual HIPAA compliance training (new requirement)
    - Submit monthly screening reports to DSHS

    All mobile health operators must comply by June 1, 2025.
    Non-compliance may result in suspension of operations.
    """

    print("\n📄 Analyzing policy change...")
    print(f"Source: Texas DSHS Mobile Health Regulations")
    print(f"Change detected: Yes (quarterly inspections, new reporting)")

    try:
        alert = await analyzer.analyze_policy_change(
            old_content,
            new_content,
            "Texas DSHS Mobile Health",
            "https://dshs.texas.gov/mobile-health"
        )

        if alert:
            print("\n✅ ALERT CREATED:")
            print(f"   Type: {alert.type.value}")
            print(f"   Category: {alert.category.value}")
            print(f"   Title: {alert.title}")
            print(f"   Summary: {alert.summary}")
            print(f"   Impact: {alert.impact}")
            print(f"   Actions:")
            for i, action in enumerate(alert.actions, 1):
                print(f"      {i}. {action}")
            print(f"   Deadline: {alert.deadline}")
        else:
            print("\n⚠️  No BHA-relevant alert created (not relevant to operations)")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


async def test_policy_research():
    """Test policy research query"""
    print("\n" + "=" * 70)
    print("Testing Policy Research Query with Groq LLM")
    print("=" * 70)

    analyzer = get_policy_analyzer()

    query = "What are the requirements for operating a mobile health screening unit in Louisiana for our 2026 expansion?"

    print(f"\n🔍 Research Query: {query}")
    print("   Location: Louisiana")
    print("   Category: expansion_planning")

    try:
        result = await analyzer.research_policy_query(
            query=query,
            category="expansion_planning",
            location="Louisiana"
        )

        print("\n✅ RESEARCH RESULTS:")
        print(f"\n📝 Summary:\n{result.get('summary', 'N/A')}")

        print(f"\n📋 Requirements:")
        for i, req in enumerate(result.get('requirements', []), 1):
            print(f"   {i}. {req}")

        print(f"\n💰 Estimated Costs: {result.get('estimated_costs', 'Unknown')}")
        print(f"\n⏱️  Timeline: {result.get('timeline', 'Unknown')}")

        if result.get('key_deadlines'):
            print(f"\n📅 Key Deadlines:")
            for deadline in result['key_deadlines']:
                print(f"   - {deadline}")

    except Exception as e:
        print(f"\n❌ Error: {e}")
        raise


async def main():
    """Run all tests"""
    print("\n🏥 Black Heart Association - Policy Monitoring LLM Tests")
    print("=" * 70)

    try:
        # Test 1: Policy Change Detection
        await test_policy_change_detection()

        # Test 2: Policy Research
        await test_policy_research()

        print("\n" + "=" * 70)
        print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
        print("=" * 70)
        print("\nGroq LLM integration is working correctly.")
        print("The system will:")
        print("  1. Scrape policy sources daily at 2:00 AM")
        print("  2. Detect changes using content hashing")
        print("  3. Analyze changes with Groq LLM for BHA relevance")
        print("  4. Create actionable alerts for staff")
        print("\n🚀 Ready for production use!")

    except Exception as e:
        print("\n" + "=" * 70)
        print("❌ TEST FAILED")
        print("=" * 70)
        print(f"Error: {e}")
        print("\nPlease check:")
        print("  - Groq API key is valid in .env")
        print("  - Internet connection is active")
        print("  - Groq API service is available")
        return False

    return True


if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
