from ai_companion.core.schedules import DEFAULT_MODE, OPERATIONAL_MODES


class ScheduleContextGenerator:
    """Class to generate context about Wurie's current operational mode."""

    @classmethod
    def get_current_activity(cls) -> str:
        """Get Wurie's current operational mode.

        Returns:
            str: Description of current operational mode
        """
        return OPERATIONAL_MODES.get(DEFAULT_MODE, "System is operational")

    @classmethod
    def get_schedule_for_day(cls, day: int) -> dict:
        """Get operational modes (same for all days).

        Args:
            day: Day of week (not used for operational modes)

        Returns:
            dict: Operational modes
        """
        return OPERATIONAL_MODES
