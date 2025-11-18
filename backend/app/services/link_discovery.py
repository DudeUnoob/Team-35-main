"""
Intelligent Link Discovery Service using Groq LLM
Identifies relevant policy links to scrape based on BHA context
"""
from typing import List, Dict, Optional
from groq import Groq
from app.config import get_settings
import json
import logging
from urllib.parse import urljoin, urlparse

logger = logging.getLogger(__name__)


class LinkDiscoveryService:
    """AI-powered link discovery and prioritization"""

    def __init__(self):
        settings = get_settings()
        self.client = Groq(api_key=settings.groq_api_key)
        self.model = "llama-3.3-70b-versatile"

    async def filter_relevant_links(
        self,
        links_data: List[Dict[str, str]],
        source_name: str,
        source_url: str,
        max_links: int = 10
    ) -> List[Dict[str, any]]:
        """
        Use LLM to filter relevant links from a page

        Args:
            links_data: List of dicts with 'url', 'text', 'context'
            source_name: Name of the source being scraped
            source_url: Base URL of the source
            max_links: Maximum number of links to return

        Returns:
            List of relevant links with priority and reason
        """
        if not links_data:
            return []

        try:
            prompt = self._create_link_filter_prompt(
                links_data,
                source_name,
                max_links
            )

            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,  # Low temperature for consistent filtering
                max_tokens=2000
            )

            filtered_links = self._parse_link_response(
                response.choices[0].message.content,
                source_url
            )

            logger.info(
                f"Filtered {len(links_data)} links down to {len(filtered_links)} "
                f"relevant links for {source_name}"
            )

            return filtered_links

        except Exception as e:
            logger.error(f"Error filtering links with LLM: {e}")
            # Fallback: return empty list rather than crash
            return []

    def _create_link_filter_prompt(
        self,
        links_data: List[Dict[str, str]],
        source_name: str,
        max_links: int
    ) -> str:
        """Create prompt for LLM link filtering"""

        # Format links for the prompt
        links_text = []
        for i, link in enumerate(links_data[:100], 1):  # Limit to 100 links max
            url = link.get('url', '')
            text = link.get('text', '')
            context = link.get('context', '')

            links_text.append(
                f"{i}. URL: {url}\n"
                f"   Link Text: {text}\n"
                f"   Context: {context[:200]}"  # Truncate context
            )

        links_str = "\n\n".join(links_text)

        return f"""You are filtering links for the Black Heart Association (BHA) policy monitoring system.

**BHA CONTEXT:**
- Mobile cardiovascular screening via "Cardi V" bus (Dallas & Houston, TX)
- FREE services: cholesterol, LDL, A1C, blood pressure, lipoprotein(a) testing
- Target: Underserved communities, health deserts, uninsured populations
- 2026 Expansion: Louisiana, Atlanta
- Sponsors: Pharmaceuticals, banks
- CRITICAL: DEI funding cuts impact operations

**MONITORING PRIORITIES:**
1. **URGENT**: DEI funding changes, mobile health permits (TX/LA/GA), compliance deadlines
2. **HIGH**: Grant opportunities, HIPAA updates, screening regulations, expansion requirements
3. **MEDIUM**: General health policy updates, cardiovascular guidelines
4. **LOW/SKIP**: Events calendars, social media, general news, unrelated states

**SOURCE:** {source_name}

**LINKS FOUND ({len(links_data)}):**

{links_str}

**TASK:** Select the TOP {max_links} most relevant links for BHA operations.

**RETURN JSON ONLY:**
```json
{{
  "relevant_links": [
    {{
      "url": "full_url_here",
      "priority": "urgent|high|medium",
      "reason": "Brief why this matters to BHA (one sentence)"
    }}
  ]
}}
```

**SELECT LINKS ABOUT:**
✓ Mobile health unit permits/regulations (TX, LA, GA)
✓ DEI funding or health equity grants
✓ Cardiovascular screening guidelines
✓ HIPAA compliance for mobile units
✓ Point-of-care testing regulations
✓ Pharmaceutical/banking sponsorship rules
✓ Grant applications for underserved communities

**SKIP LINKS ABOUT:**
✗ Events/webinars/conferences
✗ General news archives
✗ Social media links
✗ Employment/careers pages
✗ States BHA doesn't operate in (except LA, GA)
✗ Clinical research without regulatory impact

Focus on actionable policy changes, funding opportunities, and regulatory requirements."""

    def _parse_link_response(
        self,
        response: str,
        base_url: str
    ) -> List[Dict[str, any]]:
        """Parse LLM response to extract relevant links"""
        try:
            # Extract JSON from response
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
            else:
                json_str = response.strip()

            data = json.loads(json_str)
            relevant_links = data.get("relevant_links", [])

            # Convert relative URLs to absolute
            for link in relevant_links:
                if 'url' in link:
                    link['url'] = urljoin(base_url, link['url'])

            return relevant_links

        except Exception as e:
            logger.error(f"Error parsing link response: {e}")
            logger.debug(f"Response was: {response[:500]}")
            return []


# Singleton instance - lazy loaded
_link_discovery_instance = None


def get_link_discovery() -> LinkDiscoveryService:
    """Get or create the link discovery singleton"""
    global _link_discovery_instance
    if _link_discovery_instance is None:
        _link_discovery_instance = LinkDiscoveryService()
    return _link_discovery_instance
