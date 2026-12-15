from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import threading
import xml.etree.ElementTree as ET
import requests
from bs4 import BeautifulSoup

def parse_rss_links(xml_file_path: str) -> tuple[bool, str, list[dict]]:
    """
    Parses an RSS 2.0 XML file and extracts all <item> titles and <link> URLs.
    Handles:
      1. Missing RSS XML file
      2. Empty or whitespace-only XML file
      3. Malformed XML syntax
      4. Missing <item> or <link> elements
    """
    xml_path = Path(xml_file_path)

    # Error Handling 1: No RSS XML file is available
    if not xml_path.exists() or not xml_path.is_file():
        return False, f"Error: RSS XML file '{xml_path.name}' is not available.", []

    # Error Handling 2: XML file is empty
    raw_content = xml_path.read_text(encoding="utf-8").strip()
    if not raw_content:
        return False, f"Error: RSS XML file '{xml_path.name}' is empty.", []

    try:
        root = ET.fromstring(raw_content)
    except ET.ParseError as e:
        return False, f"Error: Invalid XML format in '{xml_path.name}' ({e}).", []

    items: list[dict] = []
    for item_elem in root.findall(".//item"):
        title_elem = item_elem.find("title")
        link_elem = item_elem.find("link")

        link_url = link_elem.text.strip() if (link_elem is not None and link_elem.text) else ""
        title_text = title_elem.text.strip() if (title_elem is not None and title_elem.text) else "Untitled Item"

        if link_url:
            items.append({"title": title_text, "link": link_url})

    if not items:
        return False, f"Warning: No <item> elements with valid <link> tags were found in '{xml_path.name}'.", []

    return True, f"Loaded {len(items)} link(s) from '{xml_path.name}'.", items

def _fetch_single_link(index: int, item: dict) -> tuple[int, str]:
    """Worker executed in parallel threads to fetch and clean visible text from one URL."""
    worker_name = threading.current_thread().name
    title = item["title"]
    url = item["link"]

    try:
        headers = {"User-Agent": "Mozilla/5.0 (PDFToolKit RSS Reader)"}
        response = requests.get(url, headers=headers, timeout=12)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
            tag.decompose()

        lines = [line.strip() for line in soup.get_text(separator="\n").splitlines() if line.strip()]
        clean_text = "\n".join(lines[:120])  # Keep top 120 clean lines per article for readability

        block = (
            f"{'=' * 70}\n"
            f"[{index}] {title}\n"
            f"URL    : {url}\n"
            f"Thread : {worker_name}\n"
            f"{'=' * 70}\n"
            f"{clean_text if clean_text else '[No readable body text found]'}"
        )
        return index, block

    except requests.RequestException as e:
        err_block = (
            f"{'=' * 70}\n"
            f"[{index}] {title}\n"
            f"URL    : {url}\n"
            f"Thread : {worker_name}\n"
            f"{'=' * 70}\n"
            f"Error fetching URL: {e}"
        )
        return index, err_block

def extract_rss_links_parallel(
        xml_file_path: str,
        output_file_path: str = "content/output.txt",
        max_workers: int = 5
) -> tuple[bool, str, Path | None, list[str]]:
    """
    Loads the RSS XML file, fetches all links in parallel using ThreadPoolExecutor,
    and writes the extracted content to 'output.txt'.
    """
    ok, msg, items = parse_rss_links(xml_file_path)
    if not ok:
        return False, msg, None, []

    results_by_index: dict[int, str] = {}
    thread_logs: list[str] = []

    worker_count = min(max_workers, len(items))
    with ThreadPoolExecutor(max_workers=worker_count, thread_name_prefix="RSSWorker") as executor:
        future_map = {
            executor.submit(_fetch_single_link, idx, item): item
            for idx, item in enumerate(items, start=1)
        }

        for future in as_completed(future_map):
            idx, block = future.result()
            results_by_index[idx] = block
            item = future_map[future]
            thread_logs.append(f"Completed [{idx}] {item['title']} -> {item['link']}")

    ordered_blocks = [results_by_index[i] for i in sorted(results_by_index.keys())]

    out_path = Path(output_file_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n\n".join(ordered_blocks), encoding="utf-8")

    return (
        True,
        f"Extracted {len(items)} link(s) across {worker_count} thread(s) into '{out_path.name}'.",
        out_path.resolve(),
        sorted(thread_logs)
    )
