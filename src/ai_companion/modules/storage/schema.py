"""SQL schema definitions for Supabase tables."""

# Issues table schema
ISSUES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS issues (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id TEXT NOT NULL,
    phone_number TEXT,
    category VARCHAR(50) NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    location TEXT NOT NULL,
    priority VARCHAR(20) DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high')),
    status VARCHAR(20) DEFAULT 'open' CHECK (status IN ('open', 'in_progress', 'resolved', 'closed')),
    image_url TEXT,
    audio_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT issue_priority_check CHECK (priority IN ('low', 'medium', 'high')),
    CONSTRAINT issue_status_check CHECK (status IN ('open', 'in_progress', 'resolved', 'closed'))
);

CREATE INDEX idx_issues_category ON issues(category);
CREATE INDEX idx_issues_location ON issues(location);
CREATE INDEX idx_issues_priority ON issues(priority);
CREATE INDEX idx_issues_status ON issues(status);
CREATE INDEX idx_issues_created_at ON issues(created_at DESC);
"""

# Issue responses table schema
ISSUE_RESPONSES_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS issue_responses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    issue_id UUID NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
    responder_id TEXT NOT NULL,
    response_text TEXT NOT NULL,
    audio_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT response_not_empty CHECK (response_text != '')
);

CREATE INDEX idx_issue_responses_issue_id ON issue_responses(issue_id);
CREATE INDEX idx_issue_responses_responder_id ON issue_responses(responder_id);
CREATE INDEX idx_issue_responses_created_at ON issue_responses(created_at DESC);
"""

# Users table schema
USERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    phone_number TEXT UNIQUE NOT NULL,
    name TEXT,
    location TEXT,
    language VARCHAR(10) DEFAULT 'en',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_message_at TIMESTAMP,
    issue_count INT DEFAULT 0
);

CREATE INDEX idx_users_phone_number ON users(phone_number);
CREATE INDEX idx_users_created_at ON users(created_at DESC);
"""

# Policymakers table schema
POLICYMAKERS_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS policymakers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    ministry VARCHAR(100),
    category VARCHAR(50),
    region TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_policymakers_category ON policymakers(category);
CREATE INDEX idx_policymakers_region ON policymakers(region);
"""

# Setup all tables
SETUP_SQL = f"""
{ISSUES_TABLE_SQL}

{ISSUE_RESPONSES_TABLE_SQL}

{USERS_TABLE_SQL}

{POLICYMAKERS_TABLE_SQL}
"""
