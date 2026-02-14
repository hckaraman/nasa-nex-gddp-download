"""Tests for nex_gddp.models."""

from nex_gddp.models import (
    MODELS,
    SCENARIOS,
    VARIABLES,
    get_time_end,
    list_models,
    list_scenarios,
    list_variables,
)


class TestModelRegistry:
    def test_models_count(self):
        assert len(MODELS) == 34

    def test_all_models_have_required_keys(self):
        for name, info in MODELS.items():
            assert "variant" in info, f"{name} missing variant"
            assert "grid" in info, f"{name} missing grid"
            assert "calendar" in info, f"{name} missing calendar"

    def test_grid_values(self):
        valid_grids = {"gn", "gr", "gr1"}
        for name, info in MODELS.items():
            assert info["grid"] in valid_grids, f"{name} has invalid grid '{info['grid']}'"

    def test_calendar_values(self):
        valid_calendars = {"standard", "360_day"}
        for name, info in MODELS.items():
            assert info["calendar"] in valid_calendars, f"{name} has invalid calendar"

    def test_360_day_models(self):
        expected = {"HadGEM3-GC31-LL", "HadGEM3-GC31-MM", "KACE-1-0-G", "UKESM1-0-LL"}
        actual = {name for name, info in MODELS.items() if info["calendar"] == "360_day"}
        assert actual == expected


class TestGetTimeEnd:
    def test_standard_calendar(self):
        assert get_time_end(2030, "ACCESS-CM2") == "2030-12-31T12:00:00Z"

    def test_360_day_calendar(self):
        assert get_time_end(2030, "HadGEM3-GC31-LL") == "2030-12-30T12:00:00Z"
        assert get_time_end(2030, "UKESM1-0-LL") == "2030-12-30T12:00:00Z"

    def test_unknown_model_defaults_to_standard(self):
        assert get_time_end(2030, "UNKNOWN-MODEL") == "2030-12-31T12:00:00Z"


class TestListFunctions:
    def test_list_models_returns_sorted(self):
        models = list_models()
        assert models == sorted(models)
        assert len(models) == 34

    def test_list_variables(self):
        variables = list_variables()
        assert "tasmin" in variables
        assert "tasmax" in variables
        assert "pr" in variables
        assert len(variables) == len(VARIABLES)

    def test_list_scenarios(self):
        scenarios = list_scenarios()
        assert "historical" in scenarios
        assert "ssp245" in scenarios
        assert len(scenarios) == len(SCENARIOS)
