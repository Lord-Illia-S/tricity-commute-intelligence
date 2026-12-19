import csv
import io
import zipfile
from datetime import datetime
from pathlib import Path

import requests


def get_file_date(content: bytes, origin: str) -> str:
    zip_file = io.BytesIO(content)
    with zipfile.ZipFile(zip_file) as zf:
        no_info = True
        print(zf.namelist())
        if (
            "calendar_dates.txt" in zf.namelist()
            and (origin == "gdansk" or origin == "gdynia")
            and no_info
        ):
            with zf.open("calendar_dates.txt") as raw_bytes1:
                csv_text1 = io.TextIOWrapper(raw_bytes1, encoding="utf-8-sig", newline="")
                string_data1 = csv.DictReader(csv_text1)
                dates = []
                for row in string_data1:
                    dates.append(row["date"].strip())

                text_date = min(dates)
                # to find the first date from which the zip file will be working
                # the file has dated from 10 to 30 october for example,
                # thats why we pick the min date
                # to get the start value from which the data is valid
                no_info = False

        if "feed_info.txt" in zf.namelist() and origin == "skm" and no_info:
            with zf.open("feed_info.txt") as raw_bytes2:
                csv_text2 = io.TextIOWrapper(raw_bytes2, encoding="utf-8-sig", newline="")
                string_data2 = csv.DictReader(csv_text2)
                row = next(string_data2, None)
                if row is not None:
                    text_date_str = (
                        row.get("feed_start_date") or ""
                    ).strip()  # it will not crush if there is no such value and will just put none

                    if text_date_str:
                        text_date = text_date_str
                        no_info = False

        if "calendar.txt" in zf.namelist() and origin == "skm" and no_info:
            with zf.open("calendar.txt") as raw_bytes3:
                csv_text3 = io.TextIOWrapper(raw_bytes3, encoding="utf-8-sig", newline="")
                string_data3 = csv.DictReader(csv_text3)
                dates3 = []
                for row in string_data3:
                    dates3.append(row["start_date"].strip())

                text_date = min(dates3)
                no_info = False
        if no_info:
            print("No files with dates were found")
            raise ValueError

        text_date_clean = text_date.strip()  # to remove trailing spaces
        file_date_dt = datetime.strptime(text_date_clean, "%Y%m%d")
        file_date_str = file_date_dt.date().isoformat()
        return file_date_str


def download_gtfs(base_dir=Path("data/static")) -> None:
    sources: dict[str, str] = {
        "gdansk": "https://ckan.multimediagdansk.pl/dataset/c24aa637-3619-4dc2-a171-a23eec8f2172/resource/30e783e4-2bec-4a7d-bb22-ee3e3b26ca96/download/gtfsgoogle.zip",
        "gdynia": "https://api.zdiz.gdynia.pl/pt/gtfs.zip",
        "skm": "https://www.skm.pkp.pl/gtfs-mi-kpd.zip",
    }

    for origin, url in sources.items():
        file_name: Path | None = None

        try:
            response_gtfs = requests.get(url, timeout=20)
            response_gtfs.raise_for_status()
            file_date = get_file_date(response_gtfs.content, origin)
            file_name = Path(base_dir) / origin / file_date / "gtfs.zip"
            if file_name.exists() and file_name.stat().st_size > 0:
                print(f"File {file_name} already exists")
            else:
                file_name.parent.mkdir(parents=True, exist_ok=True)
                file_name.write_bytes(response_gtfs.content)
                with zipfile.ZipFile(file_name) as z:
                    z.extractall(file_name.parent)
        except (requests.exceptions.RequestException, zipfile.BadZipFile, ValueError) as error:
            print(f"{origin}: failed ({error}), skipping")
            if file_name is not None and (file_name.parent / "stops.txt").exists():
                file_name.unlink(missing_ok=True)


if __name__ == "__main__":
    download_gtfs()
