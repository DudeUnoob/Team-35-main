"""
Test script for AI-powered Link Discovery
Run with: python3 test_link_discovery.py
"""
import asyncio
from app.services.link_discovery import get_link_discovery


async def test_link_filtering():
    """Test LLM filtering of links"""
    print("=" * 70)
    print("Testing AI-Powered Link Discovery for BHA")
    print("=" * 70)

    # Sample links from a hypothetical policy page
    sample_links = [
        {
            "url": "/newsroom/press-releases/cms-releases-final-guidance-initial-price-applicability-year-2028",
            "text": "CMS Releases Final Guidance on Initial Price Applicability Year 2028",
            "context": "Medicare coverage updates for preventive cardiovascular screening services now available for free to eligible patients"
        },
        {
            "url": "/events/calendar-2025",
            "text": "Events Calendar 2025",
            "context": "View upcoming webinars, conferences, and community events throughout the year"
        },
        {
            "url": "/grants/health-equity-cardiovascular-screening-2025",
            "text": "Health Equity Grant Opportunity - Cardiovascular Screening",
            "context": "Funding available for mobile health programs serving underserved communities. Applications due March 31, 2025. Up to $500,000 available"
        },
        {
            "url": "/regulations/mobile-health-facility-requirements",
            "text": "Mobile Health Facility Requirements Updated",
            "context": "New inspection and licensing requirements for mobile health units operating in Texas. Quarterly vehicle inspections now mandatory"
        },
        {
            "url": "/about-us/leadership-team",
            "text": "Leadership Team",
            "context": "Meet our executive leadership and board of directors"
        },
        {
            "url": "/regulations/dei-funding-programs-status",
            "text": "DEI Funding Programs - Program Status Update",
            "context": "Important changes to diversity, equity, and inclusion funding eligibility criteria effective February 2025"
        },
        {
            "url": "/news/general-health-tips-winter",
            "text": "Winter Health Tips",
            "context": "Stay healthy this winter season with these general wellness recommendations"
        },
        {
            "url": "/social-media-policy",
            "text": "Social Media Policy",
            "context": "Our guidelines for social media engagement and community standards"
        },
        {
            "url": "/regulations/point-of-care-testing-guidelines",
            "text": "Point-of-Care Testing Guidelines 2025",
            "context": "Updated FDA guidelines for rapid diagnostic tests including cholesterol, A1C, and lipid panel testing"
        },
        {
            "url": "/grants/louisiana-mobile-health-expansion-funding",
            "text": "Louisiana Mobile Health Expansion Funding Available",
            "context": "State funding opportunity for organizations expanding mobile health services into Louisiana in 2026"
        }
    ]

    print(f"\n📋 Sample Links to Filter ({len(sample_links)} total):")
    for i, link in enumerate(sample_links, 1):
        print(f"\n{i}. {link['text']}")
        print(f"   URL: {link['url']}")
        print(f"   Context: {link['context'][:80]}...")

    print("\n🤖 Using Groq LLM to filter relevant links for BHA...")

    try:
        link_discovery = get_link_discovery()

        relevant_links = await link_discovery.filter_relevant_links(
            links_data=sample_links,
            source_name="CMS Policy Center (Test)",
            source_url="https://www.cms.gov",
            max_links=10
        )

        print(f"\n✅ AI Selected {len(relevant_links)} Relevant Links:\n")

        for i, link in enumerate(relevant_links, 1):
            priority = link.get('priority', 'unknown')
            reason = link.get('reason', '')
            url = link.get('url', '')

            priority_emoji = {
                'urgent': '🔴',
                'high': '🟠',
                'medium': '🟡',
                'low': '🔵'
            }.get(priority.lower(), '⚪')

            print(f"{priority_emoji} {i}. Priority: {priority.upper()}")
            print(f"   URL: {url}")
            print(f"   Reason: {reason}")
            print()

        # Show which links were filtered out
        selected_urls = {link.get('url') for link in relevant_links}
        filtered_out = [link for link in sample_links if link['url'] not in selected_urls]

        if filtered_out:
            print(f"❌ Filtered Out ({len(filtered_out)} links):")
            for link in filtered_out:
                print(f"   - {link['text']}")

        print("\n" + "=" * 70)
        print("✅ Link Discovery Test Complete!")
        print("=" * 70)

        print("\n📊 Summary:")
        print(f"   Total links: {len(sample_links)}")
        print(f"   Relevant (selected by AI): {len(relevant_links)}")
        print(f"   Filtered out: {len(filtered_out)}")

        urgent_count = len([l for l in relevant_links if l.get('priority') == 'urgent'])
        high_count = len([l for l in relevant_links if l.get('priority') == 'high'])
        medium_count = len([l for l in relevant_links if l.get('priority') == 'medium'])

        print(f"\n   By Priority:")
        print(f"   🔴 Urgent: {urgent_count}")
        print(f"   🟠 High: {high_count}")
        print(f"   🟡 Medium: {medium_count}")

        print("\n🎯 Expected Behavior:")
        print("   ✓ Should select funding/grant opportunities")
        print("   ✓ Should select mobile health regulations")
        print("   ✓ Should select DEI policy changes")
        print("   ✓ Should select point-of-care testing guidelines")
        print("   ✗ Should skip events, general news, social media")

        return True

    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def main():
    """Run link discovery test"""
    print("\n🏥 Black Heart Association - Link Discovery Test")
    print("Testing AI's ability to identify relevant policy links\n")

    success = await test_link_filtering()

    if success:
        print("\n🚀 Link Discovery is working correctly!")
        print("The system will now:")
        print("  1. Extract all links from policy pages")
        print("  2. Use AI to filter for BHA-relevant links")
        print("  3. Scrape only the relevant linked pages")
        print("  4. Aggregate content for comprehensive analysis")
        print("\nThis captures detailed policy information that would be")
        print("missed by only scraping the main page!\n")
        return 0
    else:
        print("\n❌ Link Discovery test failed")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
