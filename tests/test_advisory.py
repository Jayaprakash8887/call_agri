"""
Tests for the Advisory Engine.
"""

import pytest
from app.models import Language, AdvisoryCategory
from app.services.advisory import AdvisoryEngine


@pytest.fixture
def advisory_engine():
    """Create an advisory engine instance for testing."""
    return AdvisoryEngine()


class TestAdvisoryEngine:
    """Test suite for AdvisoryEngine."""

    def test_seed_unavailable_advisory(self, advisory_engine):
        """Test advisory selection when seed is not available."""
        context = {
            "crop_planned": "paddy",
            "seed_available": False,
            "fertilizer_available": True,
            "irrigation_type": "borewell",
        }

        advisory = advisory_engine.select_advisory(context, Language.HINDI)

        assert advisory.advisory_id == "ADV_SEED_001"
        assert advisory.category == AdvisoryCategory.SEED_AVAILABILITY

    def test_fertilizer_unavailable_advisory(self, advisory_engine):
        """Test advisory selection when fertilizer is not available."""
        context = {
            "crop_planned": "wheat",
            "seed_available": True,
            "fertilizer_available": False,
            "irrigation_type": "canal",
        }

        advisory = advisory_engine.select_advisory(context, Language.HINDI)

        assert advisory.advisory_id == "ADV_FERT_001"
        assert advisory.category == AdvisoryCategory.FERTILIZER_AVAILABILITY

    def test_rainfed_water_advisory(self, advisory_engine):
        """Test advisory selection for rainfed farming."""
        context = {
            "crop_planned": "millet",
            "seed_available": True,
            "fertilizer_available": True,
            "irrigation_type": "rainfed",
        }

        advisory = advisory_engine.select_advisory(context, Language.HINDI)

        assert advisory.advisory_id == "ADV_WATER_001"
        assert advisory.category == AdvisoryCategory.WATER_MANAGEMENT

    def test_irrigation_inadequate_advisory(self, advisory_engine):
        """Test advisory when irrigation is inadequate."""
        context = {
            "crop_planned": "cotton",
            "seed_available": True,
            "fertilizer_available": True,
            "irrigation_type": "borewell",
            "irrigation_adequate": False,
        }

        advisory = advisory_engine.select_advisory(context, Language.HINDI)

        assert advisory.advisory_id == "ADV_WATER_001"
        assert advisory.category == AdvisoryCategory.WATER_MANAGEMENT

    def test_default_advisory(self, advisory_engine):
        """Test default advisory when all inputs are available."""
        context = {
            "crop_planned": "rice",
            "seed_available": True,
            "fertilizer_available": True,
            "irrigation_type": "canal",
            "irrigation_adequate": True,
        }

        advisory = advisory_engine.select_advisory(context, Language.HINDI)

        assert advisory.advisory_id == "ADV_GENERAL_001"
        assert advisory.category == AdvisoryCategory.GENERAL

    def test_priority_seed_over_fertilizer(self, advisory_engine):
        """Test that seed advisory takes priority over fertilizer."""
        context = {
            "seed_available": False,
            "fertilizer_available": False,
        }

        advisory = advisory_engine.select_advisory(context, Language.HINDI)

        # Seed has higher priority (10) than fertilizer (9)
        assert advisory.advisory_id == "ADV_SEED_001"

    def test_language_content(self, advisory_engine):
        """Test advisory content in different languages."""
        context = {"seed_available": False}

        for lang in [Language.KANNADA, Language.HINDI, Language.MARATHI, Language.TELUGU, Language.TAMIL]:
            advisory = advisory_engine.select_advisory(context, lang)
            assert advisory.language == lang
            assert len(advisory.text) > 0

    def test_advisory_duration(self, advisory_engine):
        """Test that advisories have reasonable duration."""
        context = {"seed_available": False}
        advisory = advisory_engine.select_advisory(context, Language.HINDI)

        # Duration should be 30-45 seconds as per requirements
        assert 30 <= advisory.duration_sec <= 45

    def test_get_all_advisories(self, advisory_engine):
        """Test retrieving all advisories."""
        advisories = advisory_engine.get_all_advisories(Language.HINDI)

        assert len(advisories) >= 4  # At least seed, fertilizer, water, general
        assert all(a.language == Language.HINDI for a in advisories)


class TestAdvisoryRules:
    """Test advisory rule matching."""

    def test_empty_context_gives_default(self, advisory_engine):
        """Test that empty context returns default advisory."""
        advisory = advisory_engine.select_advisory({}, Language.HINDI)
        assert advisory.advisory_id == "ADV_GENERAL_001"

    def test_none_values_dont_match(self, advisory_engine):
        """Test that None values don't trigger advisories."""
        context = {
            "seed_available": None,
            "fertilizer_available": None,
        }

        advisory = advisory_engine.select_advisory(context, Language.HINDI)
        assert advisory.advisory_id == "ADV_GENERAL_001"
