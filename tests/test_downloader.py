
import asyncio
import json
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from aiohttp import web

from downloader import load_config, download_all


# Local test server: no external API required
@asynccontextmanager
async def start_test_server(handler):
    app = web.Application()
    app.router.add_get("/{name}", handler)

    runner = web.AppRunner(app)
    await runner.setup()

    site = web.TCPSite(runner, "127.0.0.1", 0)
    await site.start()

    port = site._server.sockets[0].getsockname()[1]

    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        await runner.cleanup()


def create_config(tmp_path, urls, timeout=2):
    return {
        "download_directory": str(tmp_path / "downloads"),
        "timeout": timeout,
        "max_concurrent_downloads": 3,
        "api_urls": urls
    }


def test_load_valid_config(tmp_path):
    config = create_config(tmp_path, ["https://example.com/book"])

    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(config), encoding="utf-8")

    result = load_config(config_file)

    assert result["timeout"] == 2
    assert len(result["api_urls"]) == 1


def test_missing_config():
    with pytest.raises(FileNotFoundError):
        load_config("missing_config.json")


def test_empty_api_urls(tmp_path):
    config = create_config(tmp_path, [])

    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ValueError, match="non-empty list"):
        load_config(config_file)


def test_invalid_url(tmp_path):
    config = create_config(tmp_path, ["invalid-url"])

    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ValueError, match="Invalid API URL"):
        load_config(config_file)


def test_invalid_timeout(tmp_path):
    config = create_config(
        tmp_path,
        ["https://example.com/book"],
        timeout=-1
    )

    config_file = tmp_path / "config.json"
    config_file.write_text(json.dumps(config), encoding="utf-8")

    with pytest.raises(ValueError, match="positive number"):
        load_config(config_file)


@pytest.mark.asyncio
async def test_concurrent_downloads(tmp_path):

    async def book_handler(request):
        book_id = request.match_info["name"]

        return web.json_response({
            "id": book_id,
            "title": f"Library Book {book_id}"
        })

    async with start_test_server(book_handler) as base_url:

        urls = [
            f"{base_url}/1",
            f"{base_url}/2",
            f"{base_url}/3"
        ]

        config = create_config(tmp_path, urls)

        results = await download_all(config)

        assert len(results) == 3
        assert all(item["success"] for item in results)

        output_dir = Path(config["download_directory"])

        assert len(list(output_dir.glob("*.json"))) == 3


@pytest.mark.asyncio
async def test_http_error(tmp_path):

    async def error_handler(request):
        return web.json_response(
            {"error": "Server error"},
            status=500
        )

    async with start_test_server(error_handler) as base_url:

        config = create_config(
            tmp_path,
            [f"{base_url}/book"]
        )

        results = await download_all(config)

        assert results[0]["success"] is False


@pytest.mark.asyncio
async def test_timeout_error(tmp_path):

    async def slow_handler(request):
        await asyncio.sleep(0.3)
        return web.json_response({"id": 1})

    async with start_test_server(slow_handler) as base_url:

        config = create_config(
            tmp_path,
            [f"{base_url}/book"],
            timeout=0.05
        )

        results = await download_all(config)

        assert results[0]["success"] is False


@pytest.mark.asyncio
async def test_wrong_json_response(tmp_path):

    async def text_handler(request):
        return web.Response(
            text="This is not JSON",
            content_type="text/plain"
        )

    async with start_test_server(text_handler) as base_url:

        config = create_config(
            tmp_path,
            [f"{base_url}/book"]
        )

        results = await download_all(config)

        assert results[0]["success"] is False
