
import asyncio
import json
from pathlib import Path
from urllib.parse import urlparse

import aiohttp


def load_config(config_path="config.json"):
    """Load and validate project configuration."""

    path = Path(config_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"Configuration not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    if not isinstance(config, dict):
        raise ValueError("Configuration must be a JSON object")

    urls = config.get("api_urls")
    timeout = config.get("timeout")
    max_concurrent = config.get("max_concurrent_downloads")
    directory = config.get("download_directory")

    if not isinstance(urls, list) or not urls:
        raise ValueError("api_urls must be a non-empty list")

    for url in urls:
        if not isinstance(url, str) or not url.strip():
            raise ValueError(
                "Every API URL must be a non-empty string"
            )

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError(f"Invalid API URL: {url}")

    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float))
        or timeout <= 0
    ):
        raise ValueError("timeout must be a positive number")

    if (
        isinstance(max_concurrent, bool)
        or not isinstance(max_concurrent, int)
        or max_concurrent < 1
    ):
        raise ValueError(
            "max_concurrent_downloads must be a positive integer"
        )

    if not isinstance(directory, str) or not directory.strip():
        raise ValueError(
            "download_directory must be a non-empty string"
        )

    return config


async def download_one(session, url, index, semaphore, output_dir):
    """Download one JSON resource without blocking other downloads."""

    async with semaphore:
        try:
            async with session.get(url) as response:
                response.raise_for_status()
                data = await response.json()

            if not isinstance(data, (dict, list)):
                raise ValueError(
                    "API response must contain a JSON object or array"
                )

            file_path = output_dir / f"resource_{index}.json"

            content = json.dumps(
                data,
                indent=4,
                ensure_ascii=False
            )

            await asyncio.to_thread(
                file_path.write_text,
                content,
                encoding="utf-8"
            )

            print(f"Downloaded successfully: {file_path.name}")

            return {
                "success": True,
                "url": url,
                "file": str(file_path)
            }

        except (
            aiohttp.ClientError,
            asyncio.TimeoutError,
            ValueError,
            OSError
        ) as error:

            print(f"Download failed: {url} - {error}")

            return {
                "success": False,
                "url": url,
                "error": str(error)
            }


async def download_all(config):
    """Download multiple API resources concurrently."""

    output_dir = Path(config["download_directory"])
    output_dir.mkdir(parents=True, exist_ok=True)

    timeout = aiohttp.ClientTimeout(
        total=config["timeout"]
    )

    semaphore = asyncio.Semaphore(
        config["max_concurrent_downloads"]
    )

    async with aiohttp.ClientSession(timeout=timeout) as session:

        tasks = [
            download_one(
                session,
                url,
                index,
                semaphore,
                output_dir
            )
            for index, url in enumerate(
                config["api_urls"],
                start=1
            )
        ]

        results = await asyncio.gather(*tasks)

    successful = sum(
        result["success"] for result in results
    )

    print(
        f"\nDownload completed: {successful}/{len(results)} successful"
    )

    return results
