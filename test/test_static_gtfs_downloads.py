import io
import zipfile
from pathlib import Path
from unittest.mock import MagicMock, patch

from ingestion.download_static_gtfs import download_gtfs, get_file_date


def get_fake_file(origin: str, use_feed: bool) -> bytes:
    fake_zip_file = io.BytesIO()
    fake_calendar_dates = (
        "id, ip,date\n1, 2, 20260911\n2,3,         20260923\n3,4,               20261230\n"
    )

    fake_feed_info1 = "               "
    fake_feed_info2 = "id,ip,feed_start_date,number\n23,34,   20260820   , 456\n"

    fake_calendar = (
        "number,id,start_date,mid_date,end_date\n"
        "12,12,20261103, 20261130, 20261213\n"
        "24,36,   20260912   ,20261020,20261030\n"
        "77, 17,  20261214,   20261231,   20270107\n"
    )

    with zipfile.ZipFile(fake_zip_file, mode="w") as fzp:
        if origin in ("gdansk", "gdynia", "all"):
            fzp.writestr("calendar_dates.txt", fake_calendar_dates)

        if origin in ("skm", "all") and not use_feed:
            fzp.writestr("feed_info.txt", fake_feed_info1)
            fzp.writestr("calendar.txt", fake_calendar)

        if origin in ("skm", "all") and use_feed:
            fzp.writestr("feed_info.txt", fake_feed_info2)

    return fake_zip_file.getvalue()


def test_download_static_gtfs(tmp_path: Path) -> None:
    test_response = MagicMock()
    test_response.content = get_fake_file("all", False)

    with patch(
        "ingestion.download_static_gtfs.requests.get", return_value=test_response
    ) as mock_get:
        download_gtfs(base_dir=tmp_path)

        assert mock_get.call_count == 3

        for origin in ("gdansk", "gdynia", "skm"):
            if origin in ("gdansk", "gdynia"):
                file_date = get_file_date(get_fake_file(origin, False), origin)
                assert file_date == "2026-09-11"

            if origin == "skm":
                file_date1 = get_file_date(get_fake_file(origin, False), origin)
                assert file_date1 == "2026-09-12"
                file_date2 = get_file_date(get_fake_file(origin, True), origin)
                assert file_date2 == "2026-08-20"
                file_date = file_date1

            file_path = tmp_path / origin / file_date / "gtfs.zip"
            assert file_path.exists()
            assert file_path.read_bytes() == test_response.content

        download_gtfs(base_dir=tmp_path)
        assert mock_get.call_count == 6
