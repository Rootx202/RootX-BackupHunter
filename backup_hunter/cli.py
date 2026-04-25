"""
Command Line Interface for RootX-BackupHunter
"""

import argparse
import asyncio
import sys
from pathlib import Path
from typing import Optional, List

from .config import HunterConfig
from .scanner import AsyncScanner
from .reporter import ReportGenerator
from .utils import print_banner, print_colored, normalize_url


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser"""
    parser = argparse.ArgumentParser(
        prog="backup-hunter",
        description="RootX-BackupHunter - Advanced Backup File Discovery Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s -u https://example.com
  %(prog)s -u https://example.com -o results.json -f json
  %(prog)s -u https://example.com -t 100 --smart
  %(prog)s -u https://example.com -w custom_wordlist.txt
  %(prog)s -u https://example.com --bug-bounty -o report.md
  %(prog)s -u https://example.com --proxy http://127.0.0.1:8080

For more information: https://github.com/Rootx202/RootX-BackupHunter
        """
    )

    # Required arguments
    parser.add_argument(
        "-u", "--url",
        required=True,
        help="Target URL to scan (e.g., https://example.com). This is the base URL where the tool will look for backup files."
    )

    # Output options
    parser.add_argument(
        "-o", "--output",
        help="Output file path where the scan results will be saved. If not specified, results are only printed to the console."
    )
    parser.add_argument(
        "-f", "--format",
        choices=["json", "csv", "html", "markdown", "md", "txt"],
        default="json",
        help="Format for the output file (default: %(default)s). Supported: JSON, CSV, HTML, Markdown, and Plain Text."
    )

    # Performance options
    parser.add_argument(
        "-t", "--threads",
        type=int,
        default=50,
        help="Number of concurrent threads for scanning (default: %(default)s). Higher values increase speed but may trigger rate limits."
    )
    parser.add_argument(
        "-T", "--timeout",
        type=int,
        default=10,
        help="Time to wait for each request in seconds (default: %(default)s). Useful for slow targets or unstable connections."
    )
    parser.add_argument(
        "-d", "--delay",
        type=float,
        default=0.0,
        help="Time to wait between requests in seconds (default: %(default)s). Use this to avoid detection or rate limiting."
    )

    # Wordlist options
    parser.add_argument(
        "-w", "--wordlist",
        help="Path to a custom wordlist file containing paths to check for backup files (one per line)."
    )
    parser.add_argument(
        "-s", "--smart",
        action="store_true",
        default=True,
        help="Enable smart URL generation (default: True). Automatically generates variations based on filenames, dates, and domain names."
    )
    parser.add_argument(
        "-ns", "--no-smart",
        action="store_true",
        help="Disable smart URL generation. Only scan the exact paths provided in the wordlist."
    )

    # Request options
    parser.add_argument(
        "-p", "--proxy",
        help="Proxy URL for routing traffic (e.g., http://127.0.0.1:8080). Supports HTTP, SOCKS4, and SOCKS5."
    )
    parser.add_argument(
        "-a", "--user-agent",
        default="RootX-BackupHunter/1.0",
        help="Custom User-Agent header string to send with each request. Helps bypass basic bot detection."
    )
    parser.add_argument(
        "-ra", "--random-agent",
        action="store_true",
        help="Use a random User-Agent for each request from the wordlist. Helps in bypassing advanced bot detection and WAFs."
    )
    parser.add_argument(
        "-sl", "--stealth",
        action="store_true",
        help="Enable stealth mode. Automatically enables random User-Agents and adds randomized delays between requests to mimic human behavior."
    )
    parser.add_argument(
        "-l", "--follow-redirects",
        action="store_true",
        help="Follow HTTP redirects (status codes 3xx). Useful if the target moves backup files to a different location."
    )
    parser.add_argument(
        "-k", "--verify-ssl",
        action="store_true",
        help="Enable SSL certificate verification (default: False). Set this if you want to ensure the target's identity."
    )

    # Filter options
    parser.add_argument(
        "-c", "--status-codes",
        nargs="+",
        type=int,
        default=[200, 301, 302, 307, 308, 403],
        help="List of HTTP status codes to consider as potential findings (default: 200 301 302 307 308 403)."
    )
    parser.add_argument(
        "-m", "--min-size",
        type=int,
        default=0,
        help="Minimum content length (in bytes) to report as a finding. Helps filter out empty or error pages."
    )

    # Bug bounty options
    parser.add_argument(
        "-b", "--bug-bounty",
        action="store_true",
        help="Generate a professionally formatted report suitable for submission to bug bounty platforms (e.g., HackerOne)."
    )
    parser.add_argument(
        "-bp", "--bb-platform",
        choices=["hackerone", "bugcrowd", "generic"],
        default="hackerone",
        help="Platform-specific template for the bug bounty report (default: %(default)s)."
    )

    # Other options
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose output mode. Displays detailed information about each request and any errors encountered."
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 1.0.0"
    )
    parser.add_argument(
        "-nb", "--no-banner",
        action="store_true",
        help="Do not display the ASCII art banner when the tool starts."
    )

    return parser


def validate_args(args: argparse.Namespace) -> bool:
    """Validate command line arguments"""
    # Validate URL
    if not args.url.startswith(("http://", "https://")):
        print_colored("[!] Error: URL must start with http:// or https://", "red")
        return False

    # Validate threads
    if args.threads < 1 or args.threads > 500:
        print_colored("[!] Error: Threads must be between 1 and 500", "red")
        return False

    # Validate timeout
    if args.timeout < 1 or args.timeout > 300:
        print_colored("[!] Error: Timeout must be between 1 and 300 seconds", "red")
        return False

    # Validate wordlist
    if args.wordlist and not Path(args.wordlist).exists():
        print_colored(f"[!] Error: Wordlist file not found: {args.wordlist}", "red")
        return False

    return True


async def run_scan(args: argparse.Namespace) -> None:
    """Run the backup file scan"""

    # Create config
    config = HunterConfig(
        target=args.url,
        threads=args.threads,
        timeout=args.timeout,
        delay=args.delay,
        user_agent=args.user_agent,
        follow_redirects=args.follow_redirects,
        verify_ssl=args.verify_ssl,
        proxy=args.proxy,
        status_codes=args.status_codes,
        min_content_length=args.min_size,
        verbose=args.verbose,
        random_agent=args.random_agent or args.stealth,
        stealth=args.stealth,
    )

    # Apply stealth defaults
    if args.stealth:
        if config.delay == 0.0:
            config.delay = 1.0  # Set minimum delay for stealth
        if config.threads > 10:
            config.threads = 10  # Reduce threads for stealth

    # Handle smart mode
    smart_mode = args.smart and not args.no_smart

    # Create scanner
    scanner = AsyncScanner(config)

    # Load custom wordlist if provided
    wordlist_paths = None
    if args.wordlist:
        wordlist_paths = [Path(args.wordlist)]

    # Run scan
    try:
        findings = await scanner.run_with_progress(wordlist_paths, smart_mode)

        # Print results
        print("\n" + "=" * 70)
        print_colored("  SCAN RESULTS", "cyan")
        print("=" * 70)

        if not findings:
            print_colored("\n  [+] No backup files found.", "green")
        else:
            print(f"\n  [+] Found {len(findings)} backup file(s):\n")

            for i, finding in enumerate(findings, 1):
                print(f"  [{i}] {finding}")
                print()

        # Generate report
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            reporter = ReportGenerator(findings, args.url)

            if args.bug_bounty:
                reporter.generate_bug_bounty_report(output_path, args.bb_platform)
                print_colored(f"\n  [+] Bug bounty report saved: {output_path}", "green")
            else:
                reporter.generate(output_path, args.format)
                print_colored(f"\n  [+] Report saved: {output_path}", "green")

        # Print summary
        stats = scanner.findings
        print("\n" + "=" * 70)
        print_colored("  SUMMARY", "cyan")
        print("=" * 70)

        severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0, "INFO": 0}
        for f in findings:
            if f.severity in severity_counts:
                severity_counts[f.severity] += 1

        print(f"\n  Total Findings: {len(findings)}")
        print(f"  Critical:       {severity_counts['CRITICAL']}")
        print(f"  High:           {severity_counts['HIGH']}")
        print(f"  Medium:         {severity_counts['MEDIUM']}")
        print(f"  Low:            {severity_counts['LOW']}")
        print("\n" + "=" * 70)

    except KeyboardInterrupt:
        print_colored("\n\n[!] Scan interrupted by user.", "yellow")
        sys.exit(1)
    except Exception as e:
        print_colored(f"\n[!] Error: {e}", "red")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def main():
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()

    # Print banner
    if not args.no_banner:
        print_banner()

    # Validate arguments
    if not validate_args(args):
        sys.exit(1)

    # Run scan
    try:
        asyncio.run(run_scan(args))
    except KeyboardInterrupt:
        print_colored("\n\n[!] Scan interrupted by user.", "yellow")
        sys.exit(1)
    except Exception as e:
        print_colored(f"[!] Fatal error: {e}", "red")
        sys.exit(1)


if __name__ == "__main__":
    main()
