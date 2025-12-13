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
            self._validate_env_vars()
            self.logger = logging.getLogger(__name__)
            self.client: Client = create_client(
                supabase_url=settings.SUPABASE_URL,
                supabase_key=settings.SUPABASE_ANON_KEY,
            )
            self._ensure_tables_exist()
            self._initialized = True

    def _validate_env_vars(self) -> None:
        """Validate required Supabase environment variables."""
        if not settings.SUPABASE_URL or not settings.SUPABASE_ANON_KEY:
            self.logger.warning("Supabase credentials not configured. Structured data storage disabled.")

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

            response = self.client.table("issues").insert(issue_data).execute()
            self.logger.info(f"Issue stored successfully: {response.data[0]['id']}")
            return response.data[0] if response.data else None

        except Exception as e:
            self.logger.error(f"Failed to store issue: {e}")
            return None

    async def get_issues(
        self,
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

            if category:
                query = query.eq("category", category.lower())
            if location:
                query = query.eq("location", location)
            if priority:
                query = query.eq("priority", priority.lower())

            response = query.order("created_at", desc=True).range(offset, offset + limit - 1).execute()
            return response.data if response.data else []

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
            self.client.table("issues").update(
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

            response = self.client.table("issue_responses").insert(response_data).execute()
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
            all_issues = self.client.table("issues").select("id").execute()
            total_issues = len(all_issues.data) if all_issues.data else 0

            # Get issues by category
            category_stats = {}
            for issue in all_issues.data:
                category = issue.get("category", "unknown")
                category_stats[category] = category_stats.get(category, 0) + 1

            # Get high priority count
            high_priority = self.client.table("issues").select("id").eq("priority", "high").execute()
            high_priority_count = len(high_priority.data) if high_priority.data else 0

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


def get_supabase_manager() -> SupabaseManager:
    """Get or create the SupabaseManager singleton instance."""
    return SupabaseManager()
