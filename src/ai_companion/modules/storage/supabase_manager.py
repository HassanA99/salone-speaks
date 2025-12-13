"""Supabase manager for handling structured data persistence."""

import logging
from datetime import datetime
from typing import List, Optional

from supabase import Client, create_client

from ai_companion.settings import settings


class SupabaseManager:
    """Manager for Supabase database operations."""

    _instance: Optional["SupabaseManager"] = None
    _initialized: bool = False

    def __new__(cls) -> "SupabaseManager":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        """Initialize Supabase client."""
        if not self._initialized:
            # create logger first
            self.logger = logging.getLogger(__name__)
            self._validate_env_vars()
            self.client: Client = create_client(
                supabase_url=settings.SUPABASE_URL,
                supabase_key=settings.SUPABASE_ANON_KEY,
            )
            self._ensure_tables_exist()
            self._initialized = True

    def _validate_env_vars(self) -> None:
        """Validate required Supabase environment variables."""
        if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
            logging.getLogger(__name__).warning("Supabase credentials not configured. Structured data storage disabled.")

    def _ensure_tables_exist(self) -> None:
        """Ensure all required tables exist in Supabase."""
        try:
            # Check if issues table exists by trying to query it
            self.client.table("issues").select("*").limit(1).execute()
        except Exception as e:
            self.logger.warning(f"Issues table check failed: {e}. Ensure tables are created in Supabase.")

    async def store_issue(
        self,
        user_id: str,
        category: str,
        title: str,
        description: str,
        location: str,
        priority: str = "medium",
        image_url: Optional[str] = None,
        audio_url: Optional[str] = None,
        phone_number: Optional[str] = None,
    ) -> Optional[dict]:
        """Store a citizen issue in the database.

        Args:
            user_id: Unique user identifier
            category: Issue category (health, water, roads, education, etc.)
            title: Brief title of the issue
            description: Detailed description
            location: Geographic location
            priority: Priority level (low, medium, high)
            image_url: URL to attached image (optional)
            audio_url: URL to attached audio (optional)
            phone_number: User's phone number (optional)

        Returns:
            Stored issue record or None if failed
        """
        try:
            issue_data = {
                "user_id": user_id,
                "category": category.lower(),
                "title": title,
                "description": description,
                "location": location,
                "priority": priority.lower(),
                "image_url": image_url,
                "audio_url": audio_url,
                "phone_number": phone_number,
                "status": "open",
                "created_at": datetime.utcnow().isoformat(),
                "updated_at": datetime.utcnow().isoformat(),
            }

            response = await self._run_sync(lambda: self.client.table("issues").insert(issue_data).execute())
            if response and getattr(response, "data", None):
                try:
                    issue_id = response.data[0].get("id")
                except Exception:
                    issue_id = None
                if issue_id:
                    self.logger.info(f"Issue stored successfully: {issue_id}")
            return response.data[0] if response and getattr(response, "data", None) else None

        except Exception as e:
            self.logger.error(f"Failed to store issue: {e}")
            return None

    async def get_issues(
        self,
        filters: Optional[dict] = None,
        limit: int = 50,
        offset: int = 0,
        category: Optional[str] = None,
        location: Optional[str] = None,
        priority: Optional[str] = None,
    ) -> List[dict]:
        """Retrieve issues from the database with optional filters.

        Args:
            limit: Number of issues to return
            offset: Offset for pagination
            category: Filter by category
            location: Filter by location
            priority: Filter by priority level

        Returns:
            List of issue records
        """
        try:
            query = self.client.table("issues").select("*")
            # Backwards compatibility: accept `filters` key with dict as the first argument
            # (this will be added by the API layer)
            # ignore if not provided
            # Caller can supply category/location/priority separately as well
            # since the API uses filters param directly
            # The filtering will be applied below based on values present

            # If filters dict provided, use it
            if filters and isinstance(filters, dict):
                if filters.get('id'):
                    query = query.eq('id', filters['id'])
                if filters.get('category'):
                    query = query.eq('category', filters['category'].lower())
                if filters.get('location'):
                    query = query.eq('location', filters['location'])
                if filters.get('priority'):
                    query = query.eq('priority', filters['priority'].lower())

            if category:
                query = query.eq("category", category.lower())
            if location:
                query = query.eq("location", location)
            if priority:
                query = query.eq("priority", priority.lower())

            response = await self._run_sync(lambda: query.order("created_at", desc=True).range(offset, offset + limit - 1).execute())
            return response.data if response and getattr(response, "data", None) else []

        except Exception as e:
            self.logger.error(f"Failed to retrieve issues: {e}")
            return []

    async def update_issue_status(self, issue_id: str, status: str) -> bool:
        """Update the status of an issue.

        Args:
            issue_id: ID of the issue to update
            status: New status (open, in_progress, resolved, closed)

        Returns:
            True if update was successful
        """
        try:
            await self._run_sync(lambda: self.client.table("issues").update(
                {
                    "status": status.lower(),
                    "updated_at": datetime.utcnow().isoformat(),
                }
            ).eq("id", issue_id).execute()
            self.logger.info(f"Issue {issue_id} status updated to {status}")
            return True

        except Exception as e:
            self.logger.error(f"Failed to update issue status: {e}")
            return False

    async def add_response(
        self,
        issue_id: str,
        responder_id: str,
        response_text: str,
        audio_url: Optional[str] = None,
    ) -> Optional[dict]:
        """Add a policymaker response to an issue.

        Args:
            issue_id: ID of the issue
            responder_id: ID of the responding policymaker
            response_text: Response message
            audio_url: URL to audio response (optional)

        Returns:
            Stored response record or None if failed
        """
        try:
            response_data = {
                "issue_id": issue_id,
                "responder_id": responder_id,
                "response_text": response_text,
                "audio_url": audio_url,
                "created_at": datetime.utcnow().isoformat(),
            }

            response = await self._run_sync(lambda: self.client.table("issue_responses").insert(response_data).execute())
            self.logger.info(f"Response added to issue {issue_id}")
            return response.data[0] if response.data else None

        except Exception as e:
            self.logger.error(f"Failed to add response: {e}")
            return None

    async def get_issue_statistics(self) -> dict:
        """Get aggregated statistics about all issues.

        Returns:
            Dictionary with statistics
        """
        try:
            # Get total issues
            try:
                # Use count if supported by supabase client
                count_resp = await self._run_sync(lambda: self.client.table("issues").select("id", count="exact").limit(1).execute())
                total_issues = int(getattr(count_resp, "count", 0))
            except Exception:
                all_issues = await self._run_sync(lambda: self.client.table("issues").select("id,category").execute())
                total_issues = len(all_issues.data) if all_issues and getattr(all_issues, "data", None) else 0

            # Get issues by category
            category_stats = {}
            issues_for_cat = []
            if 'all_issues' in locals() and all_issues and getattr(all_issues, "data", None):
                issues_for_cat = all_issues.data
            else:
                try:
                    issues_for_cat = (await self._run_sync(lambda: self.client.table("issues").select("id,category").execute())).data
                except Exception:
                    issues_for_cat = []

            for issue in issues_for_cat:
                category = issue.get("category", "unknown")
                category_stats[category] = category_stats.get(category, 0) + 1

            # Get high priority count
            high_priority = await self._run_sync(lambda: self.client.table("issues").select("id").eq("priority", "high").execute())
            high_priority_count = len(high_priority.data) if high_priority and getattr(high_priority, "data", None) else 0

            return {
                "total_issues": total_issues,
                "high_priority_count": high_priority_count,
                "by_category": category_stats,
            }

        except Exception as e:
            self.logger.error(f"Failed to get statistics: {e}")
            return {
                "total_issues": 0,
                "high_priority_count": 0,
                "by_category": {},
            }

    async def _run_sync(self, func, *args, **kwargs):
        """Run blocking supabase client functions in a thread so async callers are not blocked."""
        import asyncio

        if callable(func):
            return await asyncio.to_thread(func, *args, **kwargs)
        return None


def get_supabase_manager() -> SupabaseManager:
    """Get or create the SupabaseManager singleton instance."""
    return SupabaseManager()



