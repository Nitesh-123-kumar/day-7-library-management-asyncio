
# Day 7 – Library Management System with Asyncio

A lightweight asynchronous downloader built using Python asyncio and aiohttp.

## Features

- Non-blocking asynchronous HTTP requests
- Concurrent API resource downloads
- JSON file storage
- Configuration using config.json
- Configurable timeout
- Maximum concurrent download limit
- Input validation
- HTTP and network error handling
- Automated async tests using Pytest

## Technologies

- Python
- asyncio
- aiohttp
- JSON
- pytest
- pytest-asyncio

## Project Structure

```text
day-7-library-management-asyncio/
├── downloads/
├── tests/
│   └── test_downloader.py
├── config.json
├── downloader.py
├── main.py
├── requirements.txt
├── README.md
├── DESIGN.md
└── .gitignore
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Nitesh-123-kumar/day-7-library-management-asyncio.git
cd day-7-library-management-asyncio
```

Create a virtual environment:

```bash
python -m venv .venv
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Project

```bash
python main.py
```

The application downloads five sample API resources concurrently and saves them inside the downloads folder.

## Configuration

Settings are stored in config.json.

- download_directory: Output folder
- timeout: Request timeout in seconds
- max_concurrent_downloads: Maximum simultaneous requests
- api_urls: API resource URLs

## Run Tests

```bash
python -m pytest -v
```

## Testing

Nine automated tests cover:

1. Valid configuration
2. Missing configuration
3. Empty API URLs
4. Invalid URLs
5. Invalid timeout
6. Concurrent downloads
7. HTTP errors
8. Timeout errors
9. Invalid JSON responses

## Storage

Downloaded API responses are stored as JSON files.

## Author

Nitesh Kesharwani

GitHub: https://github.com/Nitesh-123-kumar
