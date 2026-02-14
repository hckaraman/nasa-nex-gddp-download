"""Tests for nex_gddp.downloader."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from nex_gddp.downloader import _normalize_list, _safe_get, _download_single, download


class TestNormalizeList:
    def test_string_to_list(self):
        assert _normalize_list("tasmin") == ["tasmin"]

    def test_int_to_list(self):
        assert _normalize_list(2020) == [2020]

    def test_list_passthrough(self):
        assert _normalize_list(["a", "b"]) == ["a", "b"]

    def test_range_to_list(self):
        assert _normalize_list(range(2020, 2023)) == [2020, 2021, 2022]

    def test_validation_passes(self):
        result = _normalize_list("tasmin", allowed={"tasmin", "tasmax"}, name="variable")
        assert result == ["tasmin"]

    def test_validation_fails(self):
        with pytest.raises(ValueError, match="Unknown variable 'bad'"):
            _normalize_list("bad", allowed={"tasmin", "tasmax"}, name="variable")

    def test_validation_fails_in_list(self):
        with pytest.raises(ValueError, match="Unknown variable 'bad'"):
            _normalize_list(["tasmin", "bad"], allowed={"tasmin", "tasmax"}, name="variable")


class TestSafeGet:
    @patch("nex_gddp.downloader.requests.get")
    def test_success(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_get.return_value = mock_resp

        result = _safe_get("http://example.com", {"key": "val"})
        assert result is mock_resp

    @patch("nex_gddp.downloader.requests.get")
    def test_404_returns_none(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        result = _safe_get("http://example.com", {})
        assert result is None
        mock_get.assert_called_once()  # no retries on 404

    @patch("nex_gddp.downloader.time.sleep")
    @patch("nex_gddp.downloader.requests.get")
    def test_retries_on_500(self, mock_get, mock_sleep):
        mock_resp = MagicMock()
        mock_resp.status_code = 500
        mock_get.return_value = mock_resp

        result = _safe_get("http://example.com", {}, max_retries=3)
        assert result is None
        assert mock_get.call_count == 3

    @patch("nex_gddp.downloader.time.sleep")
    @patch("nex_gddp.downloader.requests.get")
    def test_retries_on_exception(self, mock_get, mock_sleep):
        import requests
        mock_get.side_effect = requests.exceptions.ConnectionError("fail")

        result = _safe_get("http://example.com", {}, max_retries=2)
        assert result is None
        assert mock_get.call_count == 2


class TestDownloadSingle:
    @patch("nex_gddp.downloader._safe_get")
    def test_returns_none_when_all_formats_fail(self, mock_get, tmp_path):
        mock_get.return_value = None

        with patch("nex_gddp.downloader.time.sleep"):
            result = _download_single(
                2030, "ACCESS-CM2", "r1i1p1f1", "gn",
                "ssp245", "tasmin", None, tmp_path,
            )
        assert result is None
        assert mock_get.call_count == 2  # netcdf3 + netcdf4

    @patch("nex_gddp.downloader._safe_get")
    def test_saves_file_on_success(self, mock_get, tmp_path):
        mock_resp = MagicMock()
        mock_resp.iter_content.return_value = [b"fake nc data"]
        mock_get.return_value = mock_resp

        result = _download_single(
            2030, "ACCESS-CM2", "r1i1p1f1", "gn",
            "ssp245", "tasmin", (26.0, 36.0, 30.0, 39.0), tmp_path,
        )
        assert result is not None
        assert result.exists()
        assert result.name == "tasmin_ACCESS-CM2_r1i1p1f1_gn_2030.nc"
        assert result.read_bytes() == b"fake nc data"

    @patch("nex_gddp.downloader._safe_get")
    def test_falls_back_to_netcdf4(self, mock_get, tmp_path):
        mock_resp = MagicMock()
        mock_resp.iter_content.return_value = [b"data"]
        # First call (netcdf3) fails, second (netcdf4) succeeds
        mock_get.side_effect = [None, mock_resp]

        result = _download_single(
            2030, "ACCESS-CM2", "r1i1p1f1", "gn",
            "ssp245", "tasmin", None, tmp_path,
        )
        assert result is not None
        assert mock_get.call_count == 2

    @patch("nex_gddp.downloader._safe_get")
    def test_global_bbox_when_none(self, mock_get, tmp_path):
        mock_resp = MagicMock()
        mock_resp.iter_content.return_value = [b"data"]
        mock_get.return_value = mock_resp

        _download_single(
            2030, "ACCESS-CM2", "r1i1p1f1", "gn",
            "ssp245", "tasmin", None, tmp_path,
        )
        call_params = mock_get.call_args[1]["params"]
        assert call_params["west"] == -180
        assert call_params["east"] == 180
        assert call_params["south"] == -90
        assert call_params["north"] == 90


class TestDownload:
    def test_invalid_variable(self):
        with pytest.raises(ValueError, match="Unknown variable"):
            download(variables="not_a_var", years=2020, models="ACCESS-CM2")

    def test_invalid_model(self):
        with pytest.raises(ValueError, match="Unknown model"):
            download(variables="tasmin", years=2020, models="NOT-A-MODEL")

    def test_invalid_scenario(self):
        with pytest.raises(ValueError, match="Unknown scenario"):
            download(variables="tasmin", years=2020, models="ACCESS-CM2", scenarios="bad")

    def test_invalid_bbox_length(self):
        with pytest.raises(ValueError, match="bbox must be"):
            download(variables="tasmin", years=2020, models="ACCESS-CM2", bbox=(1, 2, 3))

    def test_invalid_bbox_longitude(self):
        with pytest.raises(ValueError, match="Longitude"):
            download(variables="tasmin", years=2020, models="ACCESS-CM2", bbox=(200, 0, 10, 10))

    def test_invalid_bbox_latitude(self):
        with pytest.raises(ValueError, match="Latitude"):
            download(variables="tasmin", years=2020, models="ACCESS-CM2", bbox=(0, -100, 10, 10))

    @patch("nex_gddp.downloader._download_single")
    def test_creates_output_dirs(self, mock_dl, tmp_path):
        mock_dl.return_value = None

        download(
            variables="tasmin",
            years=2030,
            models="ACCESS-CM2",
            scenarios="ssp245",
            output_dir=tmp_path,
        )
        assert (tmp_path / "ACCESS-CM2" / "ssp245" / "tasmin").is_dir()

    @patch("nex_gddp.downloader._download_single")
    def test_returns_downloaded_paths(self, mock_dl, tmp_path):
        fake_path = tmp_path / "fake.nc"
        fake_path.touch()
        mock_dl.return_value = fake_path

        result = download(
            variables="tasmin",
            years=[2030, 2031],
            models="ACCESS-CM2",
            scenarios="ssp245",
            output_dir=tmp_path,
        )
        assert len(result) == 2

    @patch("nex_gddp.downloader._download_single")
    def test_all_models_when_none(self, mock_dl, tmp_path):
        mock_dl.return_value = None

        download(
            variables="tasmin",
            years=2030,
            models=None,
            scenarios="ssp245",
            output_dir=tmp_path,
        )
        assert mock_dl.call_count == 34
