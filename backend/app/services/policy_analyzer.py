"""
Policy Analyzer using Groq LLM
Analyzes policy changes, filters for BHA relevance, and extracts actionable intelligence
"""
from typing import Dict, List, Optional, Tuple
from groq import Groq
from app.config import get_settings
from app.models import AlertType, PolicyCategory, PolicyAlertCreate
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class PolicyAnalyzer:
    """LLM-powered policy analysis using Groq"""

    def __init__(self):
        settings = get_settings()
        self.client = Groq(api_key=settings.groq_api_key)
        self.model = "llama-3.3-70b-versatile"  # Fast and capable model

    async def analyze_policy_change(
        self,
        old_content: str,
        new_content: str,
        source_name: str,
        source_url: str
    ) -> Optional[PolicyAlertCreate]:
        """
        Analyze policy changes and determine BHA relevance
        Returns PolicyAlertCreate if relevant, None if not BHA-related
        """
        try:
            # First, detect if there are meaningful changes
            diff_prompt = self._create_diff_prompt(old_content, new_content, source_name)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": diff_prompt}],
                temperature=0.3,
                max_tokens=2000
            )

            analysis = response.choices[0].message.content

            # Parse the LLM response to structured alert
            alert = self._parse_analysis_to_alert(analysis, source_url)
            return alert

        except Exception as e:
            logger.error(f"Error analyzing policy change: {e}")
            return None

    async def research_policy_query(
        self,
        query: str,
        category: Optional[str] = None,
        location: Optional[str] = None
    ) -> Dict:
        """
        Research policy requirements using LLM
        Used for the Policy Research Tool endpoint
        """
        try:
            research_prompt = self._create_research_prompt(query, category, location)

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": research_prompt}],
                temperature=0.4,
                max_tokens=3000
            )

            # Parse structured research response
            research_result = self._parse_research_response(
                response.choices[0].message.content
            )
            return research_result

        except Exception as e:
            logger.error(f"Error researching policy: {e}")
            raise

    def _create_diff_prompt(self, old_content: str, new_content: str, source: str) -> str:
        """Create prompt for policy change detection"""
        return f"""You are a policy analyst for the Black Heart Association (BHA), a nonprofit providing FREE mobile cardiovascular health screenings in underserved communities.

**ABOUT BHA:**
- Mission: Proactive heart health screenings to save lives (founded by 3-time heart attack survivor Tara Robinson)
- Mobile Unit: "Cardi V" bus operates in Dallas & Houston, Texas
- Services: FREE screenings for cholesterol, LDL, A1C, blood pressure, lipoprotein(a) - genetic heart markers
- HIPAA compliant, no insurance required (100% free)
- Target: Underserved communities, health deserts, uninsured populations
- 2026 Expansion: Louisiana, Atlanta (hiring in these markets)
- Booked through: December 2026 (high demand)

**CRITICAL POLICY AREAS TO MONITOR:**
1. **Mobile Health Unit Operations (Cardi V bus)**
   - Vehicle permits, inspections, parking regulations
   - Mobile health facility licensing (TX, LA, GA upcoming)
   - HIPAA compliance for mobile units
   - Health department requirements for mobile screenings

2. **Funding & Grants**
   - DEI funding changes (CRITICAL: recent DEI policy changes stopped funding)
   - Health equity grants for underserved communities
   - Pharmaceutical company sponsorship regulations (primary sponsors)
   - Banking/financial institution sponsorship rules
   - Nonprofit funding restrictions

3. **Cardiovascular Screening Regulations**
   - Point-of-care testing rules (finger-prick rapid tests)
   - LDL, cholesterol, A1C, lipoprotein(a) testing requirements
   - Reporting requirements for abnormal results
   - Referral protocols to partner physicians
   - Mobile screening facility standards

4. **Expansion Planning (2026: Louisiana, Atlanta, Houston growth)**
   - New state licensing requirements
   - Interstate mobile health operations
   - Multi-state HIPAA compliance
   - Local health department permits
   - Community event regulations

PREVIOUS CONTENT from {source}:
{old_content[:3000]}

NEW CONTENT from {source}:
{new_content[:3000]}

**URGENCY CLASSIFICATION:**
- **URGENT**: Immediate action required - permits expiring, new requirements affecting Cardi V operations, DEI funding cuts, compliance deadlines
- **MONITOR**: Pending proposals, comment periods, upcoming changes in 2026 expansion states
- **FYI**: New grant opportunities, positive policy changes, informational updates

**TASK:** Analyze if there are BHA-RELEVANT changes. Respond in JSON format:

{{
  "is_relevant": true/false,
  "type": "URGENT" | "MONITOR" | "FYI",
  "category": "mobile_health_ops" | "funding_grants" | "screening_regulations" | "expansion_planning",
  "title": "Clear, actionable title",
  "summary": "2-3 sentence plain-language summary for staff",
  "impact": "Specific impact on Cardi V operations, funding, or expansion plans",
  "actions": ["Concrete action item 1", "Action 2 with deadline", "Action 3 with responsible party"],
  "deadline": "YYYY-MM-DD or null",
  "raw_text": "Exact relevant text from policy update"
}}

**EXAMPLES OF RELEVANT CHANGES:**
- New mobile health unit permit requirements in TX/LA/GA
- DEI funding program changes or cancellations
- HIPAA compliance updates for mobile screenings
- Point-of-care testing regulation changes
- Pharmaceutical/banking sponsorship rule updates
- New grant opportunities for health equity in underserved communities
- Changes to lipoprotein(a) or cholesterol screening guidelines
- Insurance partnership regulations (for uninsured referrals)

**NOT RELEVANT (ignore):**
- General health news not affecting BHA operations
- Policy changes in states BHA doesn't operate in (except LA/GA for 2026)
- Clinical research without regulatory impact
- Changes affecting hospital-based care only

If NOT relevant to BHA, set is_relevant: false and omit other fields.
Focus ONLY on ACTIONABLE changes that require staff response."""

    def _create_research_prompt(
        self,
        query: str,
        category: Optional[str],
        location: Optional[str]
    ) -> str:
        """Create prompt for policy research"""
        context = """You are a policy researcher for the Black Heart Association (BHA).

**BHA CONTEXT:**
- FREE mobile cardiovascular screenings via "Cardi V" bus in Dallas & Houston, TX
- Services: cholesterol, LDL, A1C, blood pressure, lipoprotein(a) testing (finger-prick rapid tests)
- Target: Underserved communities, health deserts, uninsured populations
- HIPAA compliant, 100% free, no insurance required
- 2026 Expansion: Louisiana, Atlanta, Houston growth
- Sponsored by: Pharmaceuticals, sometimes banks
- Critical Issue: DEI funding cuts impacted operations
- Booked through December 2026 (very high demand)"""

        location_ctx = f"\n\n**LOCATION FOCUS:** {location}" if location else ""
        category_ctx = f"\n**CATEGORY:** {category}" if category else ""

        return f"""{context}{location_ctx}{category_ctx}

**USER QUERY:** {query}

Provide actionable policy research for BHA staff in JSON format:

{{
  "summary": "Clear, actionable summary written for nonprofit staff (not lawyers). Explain what this means for Cardi V operations, funding, or expansion.",
  "requirements": [
    "Specific requirement 1 (e.g., 'Mobile health vehicle must pass annual safety inspection')",
    "Requirement 2 with context (e.g., 'HIPAA training required for all screening staff every 2 years')",
    "..."
  ],
  "estimated_costs": "Itemized cost breakdown with ranges (e.g., '$500-800 for permit, $1,200 annual insurance increase') or 'Unknown - recommend contacting [agency]'",
  "timeline": "Realistic timeline with milestones (e.g., '3-6 months: 1) Submit application (2 weeks), 2) Inspection (4-8 weeks), 3) Approval (6-12 weeks)')",
  "key_deadlines": [
    "Specific deadlines with dates if available (e.g., 'Annual permit renewal by Dec 31, 2025')",
    "Application windows (e.g., 'Grant applications open March 1-31 annually')"
  ],
  "sources": [
    "Official government URLs",
    "Relevant grant portals",
    "Contact information for key agencies"
  ]
}}

**RESEARCH FOCUS:**
- Be specific to mobile health operations, not general healthcare
- Highlight funding opportunities (especially after DEI cuts)
- Flag any permit/licensing barriers for Cardi V bus
- Note state-specific differences (TX vs LA vs GA)
- Include workarounds or exceptions for nonprofits/free services
- Mention insurance requirements (BHA serves uninsured, but may need liability coverage)

Be concrete and actionable. Avoid legal jargon. Write for busy nonprofit staff."""

    def _parse_analysis_to_alert(
        self,
        analysis: str,
        source_url: str
    ) -> Optional[PolicyAlertCreate]:
        """Parse LLM analysis response to PolicyAlertCreate"""
        try:
            # Extract JSON from response (handle markdown code blocks)
            if "```json" in analysis:
                json_str = analysis.split("```json")[1].split("```")[0].strip()
            elif "```" in analysis:
                json_str = analysis.split("```")[1].split("```")[0].strip()
            else:
                json_str = analysis.strip()

            data = json.loads(json_str)

            # Check if relevant
            if not data.get("is_relevant", False):
                return None

            # Parse deadline
            deadline = None
            if data.get("deadline"):
                try:
                    deadline = datetime.strptime(data["deadline"], "%Y-%m-%d").date()
                except:
                    pass

            return PolicyAlertCreate(
                type=AlertType(data["type"]),
                category=PolicyCategory(data["category"]),
                title=data["title"],
                summary=data["summary"],
                impact=data.get("impact"),
                actions=data.get("actions", []),
                deadline=deadline,
                raw_text=data.get("raw_text"),
                source_url=source_url
            )

        except Exception as e:
            logger.error(f"Error parsing analysis: {e}")
            return None

    def _parse_research_response(self, response: str) -> Dict:
        """Parse LLM research response"""
        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()

            return json.loads(json_str)

        except Exception as e:
            logger.error(f"Error parsing research response: {e}")
            # Return basic structure on error
            return {
                "summary": response,
                "requirements": [],
                "estimated_costs": "Unknown",
                "timeline": "Unknown",
                "sources": []
            }


# Singleton instance - lazy loaded
_policy_analyzer_instance = None


def get_policy_analyzer() -> PolicyAnalyzer:
    """Get or create the policy analyzer singleton"""
    global _policy_analyzer_instance
    if _policy_analyzer_instance is None:
        _policy_analyzer_instance = PolicyAnalyzer()
    return _policy_analyzer_instance


# For backward compatibility
policy_analyzer = None  # Will be initialized on first use
