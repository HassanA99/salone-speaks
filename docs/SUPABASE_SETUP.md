# Supabase Integration Guide

## Overview

Supabase provides structured data storage for Salone Speaks, complementing the vector database (Qdrant) for conversation history.

## Setup Instructions

### 1. Create Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Sign up or log in
3. Create a new project
4. Choose a region close to your deployment location
5. Set a strong database password

### 2. Get Your Credentials

In your Supabase project dashboard:
- Go to **Settings** → **API**
- Copy `Project URL` → `SUPABASE_URL`
- Copy `anon public` key → `SUPABASE_ANON_KEY`

Add these to your `.env` file:
```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_ANON_KEY=your_anon_key_here
```

### 3. Create Database Tables

Run the SQL schema in Supabase SQL Editor:

```sql
-- Run the schema from src/ai_companion/modules/storage/schema.py
-- Or use the following:

-- Issues Table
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
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Issue Responses Table
CREATE TABLE IF NOT EXISTS issue_responses (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    issue_id UUID NOT NULL REFERENCES issues(id) ON DELETE CASCADE,
    responder_id TEXT NOT NULL,
    response_text TEXT NOT NULL,
    audio_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Users Table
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

-- Policymakers Table
CREATE TABLE IF NOT EXISTS policymakers (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    ministry VARCHAR(100),
    category VARCHAR(50),
    region TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create Indexes for performance
CREATE INDEX idx_issues_category ON issues(category);
CREATE INDEX idx_issues_location ON issues(location);
CREATE INDEX idx_issues_priority ON issues(priority);
CREATE INDEX idx_issues_status ON issues(status);
CREATE INDEX idx_issues_created_at ON issues(created_at DESC);

CREATE INDEX idx_issue_responses_issue_id ON issue_responses(issue_id);
CREATE INDEX idx_users_phone_number ON users(phone_number);
CREATE INDEX idx_policymakers_category ON policymakers(category);
```

## Usage

### Store a Citizen Issue

```python
from ai_companion.modules.storage import get_supabase_manager

supabase = get_supabase_manager()

await supabase.store_issue(
    user_id="user_123",
    category="health",
    title="Clinic running out of medicines",
    description="The clinic in Kenema is running out of essential medicines",
    location="Kenema",
    priority="high",
    phone_number="+232xxxxxxxxx",
    image_url="https://...",  # Optional
)
```

### Retrieve Issues with Filters

```python
# Get all issues
issues = await supabase.get_issues(limit=50)

# Get issues by category
health_issues = await supabase.get_issues(
    category="health",
    limit=50
)

# Get high priority issues in a specific location
urgent_issues = await supabase.get_issues(
    location="Freetown",
    priority="high"
)
```

### Update Issue Status

```python
await supabase.update_issue_status(
    issue_id="uuid-here",
    status="in_progress"  # or "resolved", "closed"
)
```

### Add Policymaker Response

```python
await supabase.add_response(
    issue_id="uuid-here",
    responder_id="policy_123",
    response_text="We are sending a team to address this issue.",
    audio_url="https://..."  # Optional
)
```

### Get Statistics

```python
stats = await supabase.get_issue_statistics()
# Returns: {
#     "total_issues": 150,
#     "high_priority_count": 12,
#     "by_category": {"health": 45, "water": 30, ...}
# }
```

## Data Flow

```
WhatsApp Message
    ↓
Analyze with Gemini
    ↓
Store in Qdrant (for conversation memory)
    ↓
Store in Supabase (for dashboard & policymakers)
    ↓
Dashboard displays real-time data
```

## Dashboard Integration

The Salone Speaks dashboard uses Supabase data to:
- Display real-time issue statistics
- Show issue maps and filters
- Track response times
- Provide policymaker insights

## Performance Tips

1. **Use indexes**: Already created for common queries
2. **Pagination**: Always use `limit` and `offset` for large datasets
3. **Caching**: Dashboard should cache data for 5-10 minutes
4. **Row-level security**: Consider enabling RLS for production

## Troubleshooting

**Q: Connection failing?**
- Verify `SUPABASE_URL` and `SUPABASE_ANON_KEY` are correct
- Check Supabase project is active
- Ensure tables are created

**Q: Slow queries?**
- Check indexes are created
- Add more indexes on frequently filtered columns
- Use pagination to limit results

**Q: Data not syncing?**
- Verify network connectivity
- Check Supabase API status
- Review error logs

## Optional: Enable Row-Level Security

For production, enable RLS to restrict data access:

```sql
ALTER TABLE issues ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Citizens see their own issues"
    ON issues FOR SELECT
    USING (user_id = current_user_id());
```

## References

- [Supabase Documentation](https://supabase.com/docs)
- [Python Client](https://github.com/supabase-community/supabase-py)
- [SQL Editor Guide](https://supabase.com/docs/guides/database/sql-editor)
