#!/usr/bin/env python3
"""
GitHub Achievements Tracker & Profile Inspector
Usage:
    python cli/tracker.py --username <username> [--token <gh_token>]
"""

import argparse
import re
import sys
import urllib.request
import urllib.error

def fetch_html(url, token=None):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    if token:
        headers['Authorization'] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return resp.read().decode('utf-8', errors='ignore')
    except urllib.error.HTTPError as e:
        print(f"[-] HTTP Error {e.code} fetching {url}", file=sys.stderr)
        return None
    except Exception as e:
        print(f"[-] Network Error fetching {url}: {e}", file=sys.stderr)
        return None

def inspect_achievements(username, token=None):
    url = f"https://github.com/{username}?tab=achievements"
    html = fetch_html(url, token)
    if not html:
        return {}

    # Extract all img tags containing achievement
    img_tags = re.findall(r'<img[^>]+achievement[^>]+>', html, re.IGNORECASE)
    unique_badges = {}

    for tag in img_tags:
        alt_match = re.search(r'alt="Achievement:\s*([^"]+)"', tag)
        src_match = re.search(r'src="([^"]+)"', tag)
        if alt_match and src_match:
            name = alt_match.group(1).strip()
            src = src_match.group(1).strip()
            if name not in unique_badges:
                unique_badges[name] = src

    return unique_badges

def print_dashboard(username, badges):
    print("\n" + "=" * 60)
    print(f" 🏆 GITHUB ACHIEVEMENTS DASHBOARD: @{username}")
    print("=" * 60)

    known_catalog = {
        "Galaxy Brain": "Q&A Discussions (Accepted Answers)",
        "Pull Shark": "Pull Requests Merged to Default Branch",
        "Pair Extraordinaire": "Co-authored Merged Pull Requests",
        "Starstruck": "Repository Milestone Stars",
        "Quickdraw": "Issue / PR Closed within 5 Minutes",
        "YOLO": "Pull Request Merged Without Code Review",
        "Public Sponsor": "Active Public GitHub Sponsorship"
    }

    if not badges:
        print("  No public achievements found or profile is private.")
        return

    print(f"\n  Unlocked Badges ({len(badges)}):\n")
    for name, img_url in badges.items():
        desc = known_catalog.get(name, "GitHub Community Achievement")
        tier = "Standard"
        if "gold" in img_url:
            tier = "Gold (Palier Or) 🥇"
        elif "silver" in img_url:
            tier = "Silver (Palier Argent) 🥈"
        elif "bronze" in img_url:
            tier = "Bronze 🥉"
        
        print(f"  [✓] {name:<22} | {tier:<20} | {desc}")
        print(f"      CDN: {img_url}")

    missing = [b for b in known_catalog if b not in badges]
    if missing:
        print("\n  Remaining Unlocked Targets:")
        for m in missing:
            print(f"  [ ] {m:<22} - {known_catalog[m]}")

    print("\n" + "=" * 60 + "\n")

def main():
    parser = argparse.ArgumentParser(description="Inspect GitHub Profile Achievements")
    parser.add_argument("--username", "-u", default="Nitrovinzleo", help="GitHub username to inspect")
    parser.add_argument("--token", "-t", default=None, help="GitHub Personal Access Token (optional)")
    args = parser.parse_args()

    badges = inspect_achievements(args.username, args.token)
    print_dashboard(args.username, badges)

if __name__ == "__main__":
    main()
