"""Simple job description scraper using trafilatura for HTML cleaning."""

import os
from pathlib import Path
from typing import Optional, Tuple

import requests
import trafilatura
import yaml


def get_project_root() -> Path:
    """Get the project root directory."""
    # This file is at src/scraper/scraper.py, so go up 3 levels
    return Path(__file__).parent.parent.parent.absolute()


def fetch_and_parse(url: str) -> Optional[str]:
    """
    Fetch a URL and extract clean text using trafilatura.

    Args:
        url: The URL to fetch

    Returns:
        Cleaned text content or None if extraction fails
    """
    try:
        # Fetch the URL with a timeout
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        # Use trafilatura to extract main content
        extracted = trafilatura.extract(response.text)
        return extracted
    except requests.RequestException as e:
        print(f"Error fetching URL {url}: {e}")
        return None
    except Exception as e:
        print(f"Error processing URL {url}: {e}")
        return None


def save_job_to_yaml(url: str, description: str, output_dir: str = "raw_data") -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Save job data to a YAML file.

    Args:
        url: The job posting URL
        description: The extracted job description
        output_dir: Directory to save the YAML file (relative to project root)

    Returns:
        Tuple of (success: bool, file_path: str or None, error_message: str or None)
    """
    try:
        # Use absolute path based on project root
        project_root = get_project_root()
        output_path = project_root / output_dir

        # Ensure output directory exists
        output_path.mkdir(parents=True, exist_ok=True)

        # Find the next available job number
        existing_files = list(output_path.glob("job*.yaml"))
        next_num = len(existing_files) + 1

        # Create the data structure
        job_data = {"url": url, "description": description}

        # Save to YAML file
        output_file = output_path / f"job{next_num}.yaml"
        with open(output_file, "w") as f:
            yaml.dump(job_data, f, default_flow_style=False, allow_unicode=True)

        file_path = str(output_file)
        print(f"Saved job to {file_path}")
        return True, file_path, None
    except Exception as e:
        error_msg = f"Error saving job data: {str(e)}"
        print(error_msg)
        return False, None, error_msg


def scrape_job(url: str, output_dir: str = "raw_data") -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Main function to scrape a job posting from URL and save as YAML.
    
    Args:
        url: The job posting URL
        output_dir: Directory to save the YAML file
        
    Returns:
        Tuple of (success: bool, file_path: str or None, error_message: str or None)
    """
    print(f"Scraping: {url}")
    description = fetch_and_parse(url)
    
    if not description:
        return False, None, "Failed to extract content from URL"

    return save_job_to_yaml(url, description, output_dir)


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python scraper.py <url> [output_dir]")
        print("Example: python scraper.py https://example.com/job raw_data")
        sys.exit(1)

    url = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "raw_data"

    success, file_path, error = scrape_job(url, output_dir)
