"""Tests for nex_gddp.cli."""

import argparse
from unittest.mock import patch

import pytest

from nex_gddp.cli import _parse_years, _parse_bbox, main


class TestParseYears:
    def test_single_year(self):
        assert _parse_years("2020") == [2020]

    def test_year_range(self):
        assert _parse_years("2020-2023") == [2020, 2021, 2022, 2023]

    def test_comma_separated(self):
        assert _parse_years("2020,2025,2030") == [2020, 2025, 2030]

    def test_comma_separated_with_spaces(self):
        assert _parse_years("2020, 2025, 2030") == [2020, 2025, 2030]


class TestParseBbox:
    def test_valid_bbox(self):
        assert _parse_bbox("26.2,36.3,30.0,39.4") == (26.2, 36.3, 30.0, 39.4)

    def test_bbox_with_spaces(self):
        assert _parse_bbox("26.2, 36.3, 30.0, 39.4") == (26.2, 36.3, 30.0, 39.4)

    def test_wrong_number_of_values(self):
        with pytest.raises(argparse.ArgumentTypeError, match="4 values"):
            _parse_bbox("26.2,36.3,30.0")


class TestMainListCommands:
    def test_list_models(self, capsys):
        main(["list-models"])
        output = capsys.readouterr().out
        assert "ACCESS-CM2" in output
        assert len(output.strip().split("\n")) == 34

    def test_list_variables(self, capsys):
        main(["list-variables"])
        output = capsys.readouterr().out
        assert "tasmin" in output
        assert "pr" in output

    def test_list_scenarios(self, capsys):
        main(["list-scenarios"])
        output = capsys.readouterr().out
        assert "ssp245" in output
        assert "historical" in output

    def test_no_command_exits(self):
        with pytest.raises(SystemExit, match="1"):
            main([])


class TestMainDownload:
    @patch("nex_gddp.cli.download")
    def test_basic_download(self, mock_download):
        mock_download.return_value = []

        main([
            "download",
            "-v", "tasmin",
            "-y", "2030",
            "-m", "ACCESS-CM2",
            "-s", "ssp245",
            "-b", "26.2,36.3,30.0,39.4",
            "-o", "/tmp/test_out",
        ])

        mock_download.assert_called_once_with(
            variables=["tasmin"],
            years=[2030],
            models=["ACCESS-CM2"],
            scenarios=["ssp245"],
            bbox=(26.2, 36.3, 30.0, 39.4),
            output_dir="/tmp/test_out",
            max_workers=5,
        )

    @patch("nex_gddp.cli.download")
    def test_multiple_values(self, mock_download):
        mock_download.return_value = []

        main([
            "download",
            "-v", "tasmin", "tasmax",
            "-y", "2020-2022",
            "-m", "ACCESS-CM2", "MIROC6",
            "-s", "ssp245", "ssp585",
        ])

        call_kwargs = mock_download.call_args[1]
        assert call_kwargs["variables"] == ["tasmin", "tasmax"]
        assert call_kwargs["years"] == [2020, 2021, 2022]
        assert call_kwargs["models"] == ["ACCESS-CM2", "MIROC6"]
        assert call_kwargs["scenarios"] == ["ssp245", "ssp585"]

    @patch("nex_gddp.cli.download")
    def test_defaults(self, mock_download):
        mock_download.return_value = []

        main(["download", "-v", "pr", "-y", "2030"])

        call_kwargs = mock_download.call_args[1]
        assert call_kwargs["models"] is None
        assert call_kwargs["scenarios"] == ["ssp245"]
        assert call_kwargs["bbox"] is None
        assert call_kwargs["output_dir"] == "./data"
        assert call_kwargs["max_workers"] == 5
