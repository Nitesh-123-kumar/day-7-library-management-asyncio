
import asyncio
from downloader import load_config, download_all


async def main():
    print("=" * 45)
    print("   LIBRARY MANAGEMENT - ASYNC DOWNLOADER")
    print("=" * 45)

    try:
        config = load_config()

        print(f"\nTotal API URLs: {len(config['api_urls'])}")
        print("Starting concurrent downloads...\n")

        results = await download_all(config)

        successful = sum(item["success"] for item in results)
        failed = len(results) - successful

        print("\n========== FINAL REPORT ==========")
        print(f"Successful downloads: {successful}")
        print(f"Failed downloads: {failed}")
        print("==================================")

    except (OSError, ValueError, KeyError) as error:
        print(f"Application error: {error}")


if __name__ == "__main__":
    asyncio.run(main())
