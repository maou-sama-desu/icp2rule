import ipaddress
from pathlib import Path

INPUT_DIR = Path(__file__).parent / "raw_domain_list"
OUTPUT_DIR = Path(__file__).parent / "surge_domain_set"


def is_ip(value: str) -> bool:
    """Check if the string is an IP address (IPv4 or IPv6)."""
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def to_ascii_domain(domain: str) -> str:
    """Convert an IDN domain to ASCII Punycode if needed.

    Uses Python's built-in IDNA codec (RFC 3490/5891).
    """
    return domain.encode("idna").decode("ascii")


def transform_domain(domain: str) -> str | None:
    """Transform a domain for Surge rules.

    - IDN domains: convert to Punycode ASCII (e.g. 例子.com → xn--fsq.com)
    - IP addresses: keep as-is
    - Regular domains: prepend a '.'
    """
    domain = domain.strip()
    if not domain:
        return None

    # Convert IDN (e.g. 例子.com) to Punycode (xn--fsq.com)
    domain = to_ascii_domain(domain)

    # if domain.endswith(".cn"):
    #     return None

    if is_ip(domain):
        return domain

    # Regular domain: prepend '.'
    return f".{domain}"


def process_list_file(filepath: Path) -> None:
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    results: list[str] = []
    for line in lines:
        parts = line.strip().split(maxsplit=1)
        if len(parts) < 2:
            continue
        domain = parts[1]
        transformed = transform_domain(domain)
        if transformed is not None:
            results.append(transformed)

    output_path = OUTPUT_DIR / filepath.name
    with open(output_path, "w", encoding="utf-8") as f:
        for item in results:
            f.write(item + "\n")


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    list_files = sorted(INPUT_DIR.glob("*.list"))
    if not list_files:
        print("No .list files found in raw_domain_list/")
        return

    print(f"Processing {len(list_files)} file(s)...")
    for fp in list_files:
        process_list_file(fp)

    print("Done.")


if __name__ == "__main__":
    main()
