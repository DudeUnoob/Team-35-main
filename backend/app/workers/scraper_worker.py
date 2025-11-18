"""
Web Scraping Worker for Policy Monitoring
Scrapes policy sources, detects changes, and triggers LLM analysis
"""
from typing import Optional, List, Dict, Tuple
from datetime import datetime
import requests
from bs4 import BeautifulSoup, NavigableString
import logging
import hashlib
import asyncio
from urllib.parse import urljoin, urlparse
from app.services.database import db_service
from app.services.policy_analyzer import get_policy_analyzer
from app.services.link_discovery import get_link_discovery
from app.services.notification_manager import get_notification_manager
from app.models import PolicySource

logger = logging.getLogger(__name__)


class PolicyScraper:
    """Web scraper for policy sources"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'BHA-PolicyBot/1.0 (Nonprofit Health Monitoring)'
        })

    async def scrape_source(self, source: PolicySource) -> Optional[str]:
        """
        Scrape a single policy source
        Returns cleaned text content or None on error
        """
        try:
            logger.info(f"Scraping source: {source.name} ({source.url})")

            if source.source_type.value == "web_scrape":
                return await self._scrape_web(source)
            elif source.source_type.value == "api":
                return await self._scrape_api(source)
            elif source.source_type.value == "rss_feed":
                return await self._scrape_rss(source)
            else:
                logger.warning(f"Unknown source type: {source.source_type}")
                return None

        except Exception as e:
            logger.error(f"Error scraping {source.name}: {e}")
            await db_service.update_source_scrape_status(
                source.id,
                f"ERROR: {str(e)}",
                datetime.now()
            )
            return None

    async def _scrape_web(self, source: PolicySource) -> Optional[str]:
        """
        Scrape web page using BeautifulSoup
        Now with intelligent link discovery and deep scraping
        """
        try:
            response = self.session.get(source.url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')

            # Get selectors from config
            selectors = source.scrape_config.get('selectors', ['.content'])

            # Extract text from specified selectors
            content_parts = []
            for selector in selectors:
                elements = soup.select(selector)
                for elem in elements:
                    # Remove script and style elements
                    for script in elem(["script", "style"]):
                        script.decompose()
                    text = elem.get_text(separator='\n', strip=True)
                    if text:
                        content_parts.append(text)

            # Fallback: get main content if no selectors matched
            if not content_parts:
                main_content = soup.find('main') or soup.find('article') or soup.find('body')
                if main_content:
                    for script in main_content(["script", "style", "nav", "footer"]):
                        script.decompose()
                    content_parts.append(main_content.get_text(separator='\n', strip=True))

            main_page_content = '\n\n'.join(content_parts)

            # Check if link discovery is enabled for this source
            enable_link_discovery = source.scrape_config.get('enable_link_discovery', False)

            if enable_link_discovery:
                logger.info(f"Link discovery enabled for {source.name}, discovering relevant links...")

                # Extract links with context
                links_data = self._extract_links_with_context(soup, source.url)

                if links_data:
                    # Use AI to filter relevant links
                    link_discovery = get_link_discovery()
                    max_links = source.scrape_config.get('max_links_to_scrape', 10)

                    relevant_links = await link_discovery.filter_relevant_links(
                        links_data,
                        source.name,
                        source.url,
                        max_links=max_links
                    )

                    if relevant_links:
                        logger.info(f"AI selected {len(relevant_links)} relevant links for {source.name}")

                        # Save discovered links to database
                        for link in relevant_links:
                            await db_service.save_discovered_link(
                                source_id=source.id,
                                url=link['url'],
                                link_text=link.get('text', ''),
                                link_context=link.get('context', ''),
                                relevance_score=link.get('priority', 'medium'),
                                relevance_reason=link.get('reason', '')
                            )

                        # Scrape the discovered links
                        link_contents = await self._scrape_discovered_links(relevant_links)

                        # Aggregate content from main page + discovered links
                        aggregated_content = self._aggregate_content(
                            main_page_content,
                            link_contents
                        )

                        logger.info(f"Aggregated content from main page + {len(link_contents)} links for {source.name}")

                        # Update status
                        await db_service.update_source_scrape_status(
                            source.id,
                            f"SUCCESS (with {len(link_contents)} deep links)",
                            datetime.now()
                        )

                        return aggregated_content

            # Update status (no link discovery or no relevant links found)
            await db_service.update_source_scrape_status(
                source.id,
                "SUCCESS",
                datetime.now()
            )

            return main_page_content

        except Exception as e:
            logger.error(f"Web scrape error for {source.name}: {e}")
            raise

    async def _scrape_api(self, source: PolicySource) -> Optional[str]:
        """Scrape API endpoint"""
        try:
            api_endpoint = source.scrape_config.get('api_endpoint', source.url)
            headers = source.scrape_config.get('headers', {})

            response = self.session.get(api_endpoint, headers=headers, timeout=30)
            response.raise_for_status()

            # Convert JSON to text for analysis
            data = response.json()
            content = str(data)  # LLM will parse the structure

            await db_service.update_source_scrape_status(
                source.id,
                "SUCCESS",
                datetime.now()
            )

            return content

        except Exception as e:
            logger.error(f"API scrape error for {source.name}: {e}")
            raise

    async def _scrape_rss(self, source: PolicySource) -> Optional[str]:
        """Scrape RSS feed"""
        try:
            response = self.session.get(source.url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'xml')
            items = soup.find_all('item')

            content_parts = []
            for item in items[:20]:  # Limit to recent 20 items
                title = item.find('title')
                description = item.find('description')
                link = item.find('link')

                item_text = []
                if title:
                    item_text.append(f"TITLE: {title.get_text(strip=True)}")
                if description:
                    item_text.append(f"DESC: {description.get_text(strip=True)}")
                if link:
                    item_text.append(f"LINK: {link.get_text(strip=True)}")

                if item_text:
                    content_parts.append('\n'.join(item_text))

            content = '\n\n---\n\n'.join(content_parts)

            await db_service.update_source_scrape_status(
                source.id,
                "SUCCESS",
                datetime.now()
            )

            return content

        except Exception as e:
            logger.error(f"RSS scrape error for {source.name}: {e}")
            raise

    def _extract_links_with_context(
        self,
        soup: BeautifulSoup,
        base_url: str
    ) -> List[Dict[str, str]]:
        """
        Extract all links from page with surrounding context

        Returns list of dicts with:
        - url: absolute URL
        - text: link text
        - context: text surrounding the link
        """
        links_data = []
        max_links = 100  # Limit to prevent overwhelming LLM

        # Find all links
        all_links = soup.find_all('a', href=True)

        for link in all_links[:max_links]:
            href = link.get('href', '')

            # Skip javascript links, anchors, mailto, etc.
            if not href or href.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
                continue

            # Convert to absolute URL
            absolute_url = urljoin(base_url, href)

            # Skip external domains (optionally could allow configured domains)
            base_domain = urlparse(base_url).netloc
            link_domain = urlparse(absolute_url).netloc
            if link_domain and link_domain != base_domain:
                continue

            # Get link text
            link_text = link.get_text(strip=True)

            # Get context: text from parent element or surrounding text
            context = ""
            parent = link.parent
            if parent:
                # Get text from parent, removing the link text itself
                parent_text = parent.get_text(separator=' ', strip=True)
                context = parent_text[:300]  # Limit context length

            links_data.append({
                'url': absolute_url,
                'text': link_text,
                'context': context
            })

        logger.info(f"Extracted {len(links_data)} links from page")
        return links_data

    async def _scrape_discovered_links(
        self,
        relevant_links: List[Dict]
    ) -> List[Dict[str, str]]:
        """
        Scrape content from AI-discovered relevant links

        Returns list of dicts with:
        - url: link URL
        - content: scraped text content
        """
        link_contents = []

        for link in relevant_links:
            url = link.get('url')
            if not url:
                continue

            try:
                logger.info(f"Scraping discovered link: {url}")

                # Add small delay to be polite
                await asyncio.sleep(1)

                # Scrape the link
                response = self.session.get(url, timeout=30)
                response.raise_for_status()

                soup = BeautifulSoup(response.text, 'html.parser')

                # Extract main content
                main_content = soup.find('main') or soup.find('article') or soup.find('body')

                if main_content:
                    # Remove script, style, nav, footer
                    for tag in main_content(["script", "style", "nav", "footer", "header"]):
                        tag.decompose()

                    content = main_content.get_text(separator='\n', strip=True)

                    link_contents.append({
                        'url': url,
                        'content': content[:5000],  # Limit content length
                        'priority': link.get('priority', 'medium'),
                        'reason': link.get('reason', '')
                    })

                    logger.info(f"Successfully scraped {len(content)} chars from {url}")

            except Exception as e:
                logger.warning(f"Failed to scrape link {url}: {e}")
                # Continue with other links even if one fails
                continue

        return link_contents

    def _aggregate_content(
        self,
        main_content: str,
        link_contents: List[Dict[str, str]]
    ) -> str:
        """
        Aggregate content from main page and discovered links

        Format for LLM analysis with clear sections
        """
        aggregated_parts = [
            "=== MAIN PAGE CONTENT ===",
            main_content,
            ""
        ]

        for i, link_data in enumerate(link_contents, 1):
            url = link_data.get('url', '')
            priority = link_data.get('priority', '')
            reason = link_data.get('reason', '')
            content = link_data.get('content', '')

            aggregated_parts.append(
                f"=== DISCOVERED LINK {i} ({priority.upper()} PRIORITY) ===\n"
                f"URL: {url}\n"
                f"Relevance: {reason}\n"
                f"\n{content}\n"
            )

        return '\n\n'.join(aggregated_parts)

async def scrape_and_analyze_all():
    """
    Main worker function: scrapes all active sources, detects changes, analyzes with LLM
    Called by cron scheduler
    """
    logger.info("Starting policy scraping and analysis job")
    scraper = PolicyScraper()

    try:
        # Get all active sources
        sources = await db_service.get_active_sources()
        logger.info(f"Found {len(sources)} active sources to scrape")

        for source in sources:
            try:
                # Scrape the source
                new_content = await scraper.scrape_source(source)
                if not new_content:
                    continue

                # Check if content has changed
                has_changed = await db_service.content_has_changed(
                    source.id,
                    new_content
                )

                if not has_changed:
                    logger.info(f"No changes detected for {source.name}")
                    continue

                logger.info(f"Changes detected for {source.name}, analyzing...")

                # Get previous content for diff
                previous = await db_service.get_latest_content(source.id)
                old_content = previous.raw_content if previous else ""

                # Save new content to history
                await db_service.save_scraped_content(
                    source.id,
                    new_content,
                    {"source_name": source.name}
                )

                # Analyze with LLM
                analyzer = get_policy_analyzer()
                alert = await analyzer.analyze_policy_change(
                    old_content,
                    new_content,
                    source.name,
                    source.url
                )

                # Create alert if relevant
                if alert:
                    created_alert = await db_service.create_alert(alert)
                    logger.info(
                        f"Created {alert.type.value} alert: {alert.title}"
                    )

                    # Broadcast alert to all connected WebSocket clients in real-time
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
                    logger.info(f"Broadcasted alert to WebSocket clients: {alert.title}")
                else:
                    logger.info(f"No BHA-relevant changes for {source.name}")

            except Exception as e:
                logger.error(f"Error processing source {source.name}: {e}")
                continue

        logger.info("Policy scraping and analysis job completed")

    except Exception as e:
        logger.error(f"Error in scrape_and_analyze_all: {e}")
        raise


# Singleton instance
policy_scraper = PolicyScraper()
