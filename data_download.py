"""
Mateusz Konieczny, 26.11.2026
The code is used to download all the files from the voxellab dataset set up on Linux server.
"""

import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

base_url = "https://voxellab.pl/FACES/images/"
output_dir = "FACES_dataset"


def download_dir(url, local_path):
    os.makedirs(local_path, exist_ok=True)
    response = requests.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    for link in soup.find_all("a"):
        href = link.get("href")
        if not href or href.startswith("?") or href.startswith("/") or href == "../":
            continue

        full_url = urljoin(url, href)
        target_path = os.path.join(local_path, href)

        if href.endswith("/"):
            download_dir(full_url, target_path)
        else:
            print(f"Pobieranie: {full_url}")
            with open(target_path, "wb") as f:
                f.write(requests.get(full_url).content)


download_dir(base_url, output_dir)
