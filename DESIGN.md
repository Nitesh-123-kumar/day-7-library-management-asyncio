
# Design Notes – Library Management Async Downloader

## 1. Project Overview

This project demonstrates asynchronous programming using Python asyncio.
It downloads multiple API resources concurrently and saves responses as JSON files.

## 2. Technologies

- Python
- asyncio
- aiohttp
- JSON
- Pytest

## 3. Architecture

1. config.json stores application settings.
2. downloader.py validates configuration and handles asynchronous downloads.
3. main.py starts the application.
4. asyncio.gather() executes multiple download tasks concurrently.
5. aiohttp handles non-blocking HTTP requests.
6. Downloaded resources are saved in the downloads directory.

## 4. Asynchronous Processing

asyncio allows multiple network requests to make progress without waiting for each request to finish sequentially.

A semaphore limits the number of concurrent requests.

## 5. Configuration Management

Application settings are separated from Python code and stored in config.json.

Settings include:
- API URLs
- Request timeout
- Download directory
- Maximum concurrent downloads

## 6. Input Validation

- API URL list cannot be empty.
- URLs must use HTTP or HTTPS.
- Timeout must be positive.
- Maximum concurrent downloads must be a positive integer.
- Download directory must be valid text.

## 7. Error Handling

- Missing configuration file
- Invalid configuration
- Network errors
- HTTP errors
- Timeout errors
- Invalid JSON responses
- File storage errors

## 8. Testing

Pytest and pytest-asyncio are used for automated testing.

Nine tests cover normal operation and edge cases.

## 9. Storage

Downloaded resources are saved as individual JSON files.

## 10. Limitations

- Uses sample API resources.
- Downloaded data is stored locally.
- No permanent database is connected.
- API availability depends on network connectivity.
