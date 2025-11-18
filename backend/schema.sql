-- BHA Policy Monitoring Database Schema
-- Run this in Supabase SQL Editor to create tables

-- Policy alerts table: stores processed policy changes with actionable info
CREATE TABLE IF NOT EXISTS policy_alerts (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    type TEXT NOT NULL CHECK (type IN ('URGENT', 'MONITOR', 'FYI')),
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    raw_text TEXT,
    impact TEXT,
    actions JSONB DEFAULT '[]'::jsonb,
    deadline DATE,
    category TEXT NOT NULL CHECK (category IN (
        'mobile_health_ops',
        'funding_grants',
        'screening_regulations',
        'expansion_planning'
    )),
    source_url TEXT,
    handled BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Policy sources table: tracks web scraping targets and last scrape status
CREATE TABLE IF NOT EXISTS policy_sources (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    url TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN (
        'web_scrape',
        'api',
        'rss_feed'
    )),
    category TEXT NOT NULL,
    active BOOLEAN DEFAULT TRUE,
    last_scraped_at TIMESTAMP WITH TIME ZONE,
    last_scrape_status TEXT,
    scrape_config JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Policy history table: stores raw scraped content for change detection
CREATE TABLE IF NOT EXISTS policy_history (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    source_id UUID REFERENCES policy_sources(id) ON DELETE CASCADE,
    content_hash TEXT NOT NULL,
    raw_content TEXT NOT NULL,
    scraped_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb,
    link_sources JSONB DEFAULT '{}'::jsonb  -- Stores content from discovered links
);

-- Policy discovered links table: tracks AI-evaluated links from source pages
CREATE TABLE IF NOT EXISTS policy_discovered_links (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    source_id UUID REFERENCES policy_sources(id) ON DELETE CASCADE,
    url TEXT NOT NULL,
    link_text TEXT,
    link_context TEXT,  -- Text surrounding the link on page
    relevance_score TEXT CHECK (relevance_score IN ('urgent', 'high', 'medium', 'low')),
    relevance_reason TEXT,  -- Why LLM selected this link
    last_scraped_at TIMESTAMP WITH TIME ZONE,
    content_hash TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(source_id, url)  -- Prevent duplicate links per source
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_policy_alerts_type ON policy_alerts(type);
CREATE INDEX IF NOT EXISTS idx_policy_alerts_handled ON policy_alerts(handled);
CREATE INDEX IF NOT EXISTS idx_policy_alerts_category ON policy_alerts(category);
CREATE INDEX IF NOT EXISTS idx_policy_alerts_created_at ON policy_alerts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_policy_sources_active ON policy_sources(active);
CREATE INDEX IF NOT EXISTS idx_policy_history_source_id ON policy_history(source_id);
CREATE INDEX IF NOT EXISTS idx_discovered_links_source_id ON policy_discovered_links(source_id);
CREATE INDEX IF NOT EXISTS idx_discovered_links_relevance ON policy_discovered_links(relevance_score);
CREATE INDEX IF NOT EXISTS idx_discovered_links_active ON policy_discovered_links(is_active);

-- Trigger to auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_policy_alerts_updated_at
    BEFORE UPDATE ON policy_alerts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Insert default policy sources (BHA-specific with AI link discovery enabled)
INSERT INTO policy_sources (name, url, source_type, category, scrape_config) VALUES
    -- Texas (current operations: Dallas & Houston)
    ('Texas HHS Mobile Health', 'https://www.hhs.texas.gov/services/health', 'web_scrape', 'mobile_health_ops',
     '{"selectors": [".content", ".regulations", ".news"], "enable_link_discovery": true, "max_links_to_scrape": 8}'::jsonb),
    ('Texas DSHS Licensing', 'https://www.dshs.texas.gov/licensing', 'web_scrape', 'mobile_health_ops',
     '{"selectors": [".main-content", ".updates"], "enable_link_discovery": true, "max_links_to_scrape": 5}'::jsonb),

    -- Louisiana (2026 expansion)
    ('Louisiana DHH', 'https://ldh.la.gov/', 'web_scrape', 'expansion_planning',
     '{"selectors": [".news", ".regulations", ".content"], "enable_link_discovery": true, "max_links_to_scrape": 8}'::jsonb),
    ('Louisiana Mobile Health Units', 'https://ldh.la.gov/page/mobile-health', 'web_scrape', 'expansion_planning',
     '{"selectors": [".content", ".requirements"], "enable_link_discovery": true, "max_links_to_scrape": 6}'::jsonb),

    -- Georgia (2026 expansion: Atlanta)
    ('Georgia DPH', 'https://dph.georgia.gov/', 'web_scrape', 'expansion_planning',
     '{"selectors": [".news", ".alerts", ".content"], "enable_link_discovery": true, "max_links_to_scrape": 6}'::jsonb),

    -- Federal Funding & Grants (AI link discovery for grant details)
    ('Grants.gov Health Equity', 'https://www.grants.gov/search-results-detail', 'api', 'funding_grants',
     '{"api_endpoint": "https://www.grants.gov/grantsws/rest/opportunities/search/", "keywords": ["health equity", "cardiovascular", "underserved", "mobile health"]}'::jsonb),
    ('HRSA Community Health', 'https://www.hrsa.gov/grants/find-funding', 'web_scrape', 'funding_grants',
     '{"selectors": [".funding-opportunity", ".news"], "enable_link_discovery": true, "max_links_to_scrape": 10}'::jsonb),
    ('CDC Heart Disease Grants', 'https://www.cdc.gov/heart-disease/grants/', 'web_scrape', 'funding_grants',
     '{"selectors": [".grant-listing", ".news"], "enable_link_discovery": true, "max_links_to_scrape": 10}'::jsonb),

    -- DEI Funding Watch (critical after recent cuts)
    ('Federal DEI Policy Updates', 'https://www.federalregister.gov/', 'web_scrape', 'funding_grants',
     '{"selectors": [".document-content"], "keywords": ["diversity", "equity", "inclusion", "DEI"], "enable_link_discovery": true, "max_links_to_scrape": 5}'::jsonb),

    -- Screening Regulations
    ('CMS Medicare Coverage', 'https://www.cms.gov/medicare-coverage-database', 'web_scrape', 'screening_regulations',
     '{"selectors": [".coverage-decision", ".news"]}'::jsonb),
    ('FDA Point-of-Care Testing', 'https://www.fda.gov/medical-devices/vitro-diagnostics/point-care-diagnostics', 'web_scrape', 'screening_regulations',
     '{"selectors": [".content", ".regulatory-updates"]}'::jsonb),
    ('CLIA Waived Tests', 'https://www.cms.gov/medicare/quality/clinical-laboratory-improvement-amendments', 'web_scrape', 'screening_regulations',
     '{"selectors": [".content", ".updates"]}'::jsonb),

    -- HIPAA & Mobile Health Compliance
    ('HHS HIPAA Updates', 'https://www.hhs.gov/hipaa/for-professionals/index.html', 'web_scrape', 'mobile_health_ops',
     '{"selectors": [".news", ".guidance", ".content"]}'::jsonb),

    -- Cardiovascular Screening Guidelines
    ('AHA Guidelines', 'https://professional.heart.org/en/science-news', 'web_scrape', 'screening_regulations',
     '{"selectors": [".news-item", ".guideline"]}'::jsonb),
    ('ACC Clinical Guidelines', 'https://www.acc.org/latest-in-cardiology', 'web_scrape', 'screening_regulations',
     '{"selectors": [".content", ".guideline"]}'::jsonb)
ON CONFLICT (name) DO NOTHING;

COMMENT ON TABLE policy_alerts IS 'Stores processed policy alerts with actionable intelligence';
COMMENT ON TABLE policy_sources IS 'Tracks all monitored policy sources and scraping configuration';
COMMENT ON TABLE policy_history IS 'Maintains history of scraped content for change detection';

-- BHA Policy Monitoring Database Schema
-- Run this in Supabase SQL Editor to create tables

-- Policy alerts table: stores processed policy changes with actionable info
CREATE TABLE IF NOT EXISTS policy_alerts (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    type TEXT NOT NULL CHECK (type IN ('URGENT', 'MONITOR', 'FYI')),
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    raw_text TEXT,
    impact TEXT,
    actions JSONB DEFAULT '[]'::jsonb,
    deadline DATE,
    category TEXT NOT NULL CHECK (category IN (
        'mobile_health_ops',
        'funding_grants',
        'screening_regulations',
        'expansion_planning'
    )),
    source_url TEXT,
    handled BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Policy sources table: tracks web scraping targets and last scrape status
CREATE TABLE IF NOT EXISTS policy_sources (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    url TEXT NOT NULL,
    source_type TEXT NOT NULL CHECK (source_type IN (
        'web_scrape',
        'api',
        'rss_feed'
    )),
    category TEXT NOT NULL,
    active BOOLEAN DEFAULT TRUE,
    last_scraped_at TIMESTAMP WITH TIME ZONE,
    last_scrape_status TEXT,
    scrape_config JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Policy history table: stores raw scraped content for change detection
CREATE TABLE IF NOT EXISTS policy_history (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    source_id UUID REFERENCES policy_sources(id) ON DELETE CASCADE,
    content_hash TEXT NOT NULL,
    raw_content TEXT NOT NULL,
    scraped_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    metadata JSONB DEFAULT '{}'::jsonb,
    link_sources JSONB DEFAULT '{}'::jsonb  -- Stores content from discovered links
);

-- Policy discovered links table: tracks AI-evaluated links from source pages
CREATE TABLE IF NOT EXISTS policy_discovered_links (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    source_id UUID REFERENCES policy_sources(id) ON DELETE CASCADE,
    url TEXT NOT NULL,
    link_text TEXT,
    link_context TEXT,  -- Text surrounding the link on page
    relevance_score TEXT CHECK (relevance_score IN ('urgent', 'high', 'medium', 'low')),
    relevance_reason TEXT,  -- Why LLM selected this link
    last_scraped_at TIMESTAMP WITH TIME ZONE,
    content_hash TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(source_id, url)  -- Prevent duplicate links per source
);

-- Create indexes for better query performance
CREATE INDEX IF NOT EXISTS idx_policy_alerts_type ON policy_alerts(type);
CREATE INDEX IF NOT EXISTS idx_policy_alerts_handled ON policy_alerts(handled);
CREATE INDEX IF NOT EXISTS idx_policy_alerts_category ON policy_alerts(category);
CREATE INDEX IF NOT EXISTS idx_policy_alerts_created_at ON policy_alerts(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_policy_sources_active ON policy_sources(active);
CREATE INDEX IF NOT EXISTS idx_policy_history_source_id ON policy_history(source_id);
CREATE INDEX IF NOT EXISTS idx_discovered_links_source_id ON policy_discovered_links(source_id);
CREATE INDEX IF NOT EXISTS idx_discovered_links_relevance ON policy_discovered_links(relevance_score);
CREATE INDEX IF NOT EXISTS idx_discovered_links_active ON policy_discovered_links(is_active);

-- Trigger to auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

CREATE TRIGGER update_policy_alerts_updated_at
    BEFORE UPDATE ON policy_alerts
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Insert default policy sources (BHA-specific)
INSERT INTO policy_sources (name, url, source_type, category, scrape_config) VALUES
    -- Texas (current operations: Dallas & Houston)
    ('Texas HHS Mobile Health', 'https://www.hhs.texas.gov/services/health', 'web_scrape', 'mobile_health_ops',
     '{"selectors": [".content", ".regulations", ".news"]}'::jsonb),
    ('Texas DSHS Licensing', 'https://www.dshs.texas.gov/licensing', 'web_scrape', 'mobile_health_ops',
     '{"selectors": [".main-content", ".updates"]}'::jsonb),

    -- Louisiana (2026 expansion)
    ('Louisiana DHH', 'https://ldh.la.gov/', 'web_scrape', 'expansion_planning',
     '{"selectors": [".news", ".regulations", ".content"]}'::jsonb),
    ('Louisiana Mobile Health Units', 'https://ldh.la.gov/page/mobile-health', 'web_scrape', 'expansion_planning',
     '{"selectors": [".content", ".requirements"]}'::jsonb),

    -- Georgia (2026 expansion: Atlanta)
    ('Georgia DPH', 'https://dph.georgia.gov/', 'web_scrape', 'expansion_planning',
     '{"selectors": [".news", ".alerts", ".content"]}'::jsonb),

    -- Federal Funding & Grants
    ('Grants.gov Health Equity', 'https://www.grants.gov/search-results-detail', 'api', 'funding_grants',
     '{"api_endpoint": "https://www.grants.gov/grantsws/rest/opportunities/search/", "keywords": ["health equity", "cardiovascular", "underserved", "mobile health"]}'::jsonb),
    ('HRSA Community Health', 'https://www.hrsa.gov/grants/find-funding', 'web_scrape', 'funding_grants',
     '{"selectors": [".funding-opportunity", ".news"]}'::jsonb),
    ('CDC Heart Disease Grants', 'https://www.cdc.gov/heart-disease/grants/', 'web_scrape', 'funding_grants',
     '{"selectors": [".grant-listing", ".news"]}'::jsonb),

    -- DEI Funding Watch (critical after recent cuts)
    ('Federal DEI Policy Updates', 'https://www.federalregister.gov/', 'web_scrape', 'funding_grants',
     '{"selectors": [".document-content"], "keywords": ["diversity", "equity", "inclusion", "DEI"]}'::jsonb),

    -- Screening Regulations
    ('CMS Medicare Coverage', 'https://www.cms.gov/medicare-coverage-database', 'web_scrape', 'screening_regulations',
     '{"selectors": [".coverage-decision", ".news"]}'::jsonb),
    ('FDA Point-of-Care Testing', 'https://www.fda.gov/medical-devices/vitro-diagnostics/point-care-diagnostics', 'web_scrape', 'screening_regulations',
     '{"selectors": [".content", ".regulatory-updates"]}'::jsonb),
    ('CLIA Waived Tests', 'https://www.cms.gov/medicare/quality/clinical-laboratory-improvement-amendments', 'web_scrape', 'screening_regulations',
     '{"selectors": [".content", ".updates"]}'::jsonb),

    -- HIPAA & Mobile Health Compliance
    ('HHS HIPAA Updates', 'https://www.hhs.gov/hipaa/for-professionals/index.html', 'web_scrape', 'mobile_health_ops',
     '{"selectors": [".news", ".guidance", ".content"]}'::jsonb),

    -- Cardiovascular Screening Guidelines
    ('AHA Guidelines', 'https://professional.heart.org/en/science-news', 'web_scrape', 'screening_regulations',
     '{"selectors": [".news-item", ".guideline"]}'::jsonb),
    ('ACC Clinical Guidelines', 'https://www.acc.org/latest-in-cardiology', 'web_scrape', 'screening_regulations',
     '{"selectors": [".content", ".guideline"]}'::jsonb)
ON CONFLICT (name) DO NOTHING;

COMMENT ON TABLE policy_alerts IS 'Stores processed policy alerts with actionable intelligence';
COMMENT ON TABLE policy_sources IS 'Tracks all monitored policy sources and scraping configuration';
COMMENT ON TABLE policy_history IS 'Maintains history of scraped content for change detection';

-- Poverty heatmap data: supports mapping underserved areas
CREATE TABLE IF NOT EXISTS zip_poverty (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    zip_code TEXT NOT NULL,
    state TEXT,
    county TEXT,
    poverty_rate NUMERIC,
    below_poverty INTEGER,
    population INTEGER,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    data_source TEXT,
    last_refreshed DATE DEFAULT CURRENT_DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_zip_poverty_zip ON zip_poverty(zip_code);
CREATE INDEX IF NOT EXISTS idx_zip_poverty_rate ON zip_poverty(poverty_rate DESC);

-- Demographic metrics table: stores aggregated demographic segments for analytics
CREATE TABLE IF NOT EXISTS demographic_segments (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    category TEXT NOT NULL CHECK (category IN ('age_range', 'insurance_status', 'geography', 'gender', 'race_ethnicity')),
    label TEXT NOT NULL,
    count INTEGER DEFAULT 0,
    percentage NUMERIC,
    metadata JSONB DEFAULT '{}'::jsonb,
    geography JSONB DEFAULT '{}'::jsonb,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_demographic_segments_category ON demographic_segments(category);
CREATE UNIQUE INDEX IF NOT EXISTS uq_demographic_segments_category_label ON demographic_segments(category, label);
