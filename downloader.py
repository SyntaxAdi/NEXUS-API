"""
Fetches required data assets from the configured remote source.
"""

import logging
import os
import sys

from huggingface_hub import hf_hub_download

import config

# Suppress noisy HTTP request logs
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("huggingface_hub").setLevel(logging.WARNING)
logging.getLogger("hf_xet").setLevel(logging.WARNING)

logger = logging.getLogger("nexus")
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

# Track download status (readable from server)
status = {
    "state": "idle",      # idle | downloading | done | error
    "current_file": None,
    "completed": [],
    "failed": [],
    "total": 0,
}


def download_files() -> list[str]:
    """Download files in the configured range. Returns list of local paths."""
    if not config.HF_TOKEN:
        logger.error("Auth token is not configured.")
        status["state"] = "error"
        return []

    total = config.DOWNLOAD_RANGE_END - config.DOWNLOAD_RANGE_START + 1
    status["total"] = total
    status["state"] = "downloading"
    logger.info(f"Syncing {total} asset(s)...")

    os.makedirs(config.DATA_DIR, exist_ok=True)

    downloaded: list[str] = []

    for i in range(config.DOWNLOAD_RANGE_START, config.DOWNLOAD_RANGE_END + 1):
        filename = f"{config.FILE_PREFIX}{i:03d}{config.FILE_EXTENSION}"
        dest_path = os.path.join(config.DATA_DIR, filename)
        status["current_file"] = f"asset_{i:03d}"

        if os.path.exists(dest_path):
            size_gb = os.path.getsize(dest_path) / (1024 ** 3)
            logger.info(f"Asset {i:03d} cached ({size_gb:.2f} GB)")
            status["completed"].append(f"asset_{i:03d}")
            downloaded.append(dest_path)
            continue

        logger.info(f"Fetching asset {i:03d}...")
        try:
            local_path = hf_hub_download(
                repo_id=config.HF_REPO,
                filename=filename,
                repo_type="dataset",
                token=config.HF_TOKEN,
                local_dir=config.DATA_DIR,
            )
            size_gb = os.path.getsize(local_path) / (1024 ** 3)
            logger.info(f"Asset {i:03d} ready ({size_gb:.2f} GB)")
            status["completed"].append(f"asset_{i:03d}")
            downloaded.append(local_path)
        except Exception as e:
            logger.error(f"Asset {i:03d} failed: {e}")
            status["failed"].append(f"asset_{i:03d}")

    status["state"] = "done"
    status["current_file"] = None
    logger.info(f"Sync complete. {len(downloaded)}/{total} asset(s) ready.")
    return downloaded


if __name__ == "__main__":
    paths = download_files()
    print(f"\n{len(paths)} asset(s) ready.")
