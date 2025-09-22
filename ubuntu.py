import requests
import os
import hashlib
from urllib.parse import urlparse
import uuid

def get_filename_from_url(url: str) -> str:
    """Extract a filename from the URL or generate one if missing."""
    parsed_url = urlparse(url)
    filename = os.path.basename(parsed_url.path)

    # If no filename or missing extension, generate one
    if not filename or "." not in filename:
        filename = f"image_{uuid.uuid4().hex}.jpg"
    return filename

def is_duplicate(filepath: str, content: bytes) -> bool:
    """Check if the file already exists with the same hash (avoid duplicates)."""
    if not os.path.exists(filepath):
        return False
    
    # Compare hash of existing file vs new content
    existing_hash = hashlib.md5(open(filepath, "rb").read()).hexdigest()
    new_hash = hashlib.md5(content).hexdigest()
    return existing_hash == new_hash

def fetch_image(url: str, save_dir: str = "Fetched_Images"):
    """Download an image from a URL and save it with proper checks."""
    try:
        # Ensure directory exists
        os.makedirs(save_dir, exist_ok=True)

        # Fetch the image with headers for safer handling
        headers = {"User-Agent": "UbuntuImageFetcher/1.0"}
        response = requests.get(url, headers=headers, timeout=10, stream=True)
        response.raise_for_status()

        # Check content type before saving
        content_type = response.headers.get("Content-Type", "")
        if not content_type.startswith("image/"):
            print(f"✗ Skipped (not an image): {url}")
            return

        # Extract or generate filename
        filename = get_filename_from_url(url)
        filepath = os.path.join(save_dir, filename)

        # Read content in memory (for duplicate detection)
        content = response.content

        # Prevent saving duplicates
        if is_duplicate(filepath, content):
            print(f"⚠ Duplicate skipped: {filename}")
            return

        # Save in binary mode
        with open(filepath, "wb") as f:
            f.write(content)

        print(f"✓ Successfully fetched: {filename}")
        print(f"✓ Image saved to {filepath}")

    except requests.exceptions.RequestException as e:
        print(f"✗ Connection error: {e}")
    except Exception as e:
        print(f"✗ Unexpected error: {e}")

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")

    choice = input("Do you want to (1) Enter URLs manually or (2) Load from urls.txt? [1/2]: ").strip()

    urls = []
    if choice == "1":
        urls = input("Please enter one or more image URLs (separated by spaces): ").split()
    elif choice == "2":
        try:
            with open("urls.txt", "r") as file:
                urls = [line.strip() for line in file if line.strip()]
            print(f"✓ Loaded {len(urls)} URLs from urls.txt")
        except FileNotFoundError:
            print("✗ urls.txt file not found. Please create it and add URLs (one per line).")
            return
    else:
        print("✗ Invalid choice. Please restart and choose 1 or 2.")
        return

    for url in urls:
        fetch_image(url)

    print("\nConnection strengthened. Community enriched.")

if __name__ == "__main__":
    main()
