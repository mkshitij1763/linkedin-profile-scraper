import os
import sys
import json
import argparse
from apify_client import ApifyClient

ACTOR_ID = "harvestapi/linkedin-profile-scraper"


def _extract_emails(raw: list) -> list[str]:
    result = []
    for item in raw:
        if isinstance(item, str):
            result.append(item)
        elif isinstance(item, dict):
            email = item.get("email") or item.get("address") or item.get("value") or item.get("emailAddress")
            if email:
                result.append(str(email))
            else:
                for v in item.values():
                    if isinstance(v, str) and "@" in v:
                        result.append(v)
                        break
    return result


def scrape_profiles(urls: list[str], token: str) -> list[dict]:
    client = ApifyClient(token)

    run = client.actor(ACTOR_ID).call(run_input={
        "profileScraperMode": "Profile details + email search ($10 per 1k)",
        "queries": urls,
    })

    if run.status != "SUCCEEDED":
        raise RuntimeError(f"Actor run failed: {run.status} (run ID: {run.id})")

    results = []
    for item in client.dataset(run.default_dataset_id).list_items().items:
        results.append({
            "name":      f"{item.get('firstName', '')} {item.get('lastName', '')}".strip(),
            "headline":  item.get("headline", ""),
            "role":      (item.get("currentPosition") or [{}])[0].get("position", ""),
            "company":   (item.get("currentPosition") or [{}])[0].get("companyName", ""),
            "location":  item.get("location", {}).get("linkedinText", ""),
            "linkedin":  item.get("linkedinUrl", ""),
            "emails":    _extract_emails(item.get("emails", [])),
        })
    return results


def print_results(results: list[dict]) -> None:
    for r in results:
        emails = ", ".join(r["emails"]) if r["emails"] else "No email found"
        print(f"Name      : {r['name'] or 'Unknown'}")
        print(f"Headline  : {r['headline']}")
        print(f"Role      : {r['role']} @ {r['company']}")
        print(f"Location  : {r['location']}")
        print(f"LinkedIn  : {r['linkedin']}")
        print(f"Emails    : {emails}")
        print("-" * 60)
        print()


def main():
    parser = argparse.ArgumentParser(
        description="Find emails and profile info from LinkedIn URLs using Apify.",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--urls",
        nargs="+",
        metavar="URL",
        help="One or more LinkedIn profile URLs.",
    )
    parser.add_argument(
        "--file",
        metavar="PATH",
        help="CSV file with LinkedIn URLs (comma-separated, one row or many).",
    )
    parser.add_argument(
        "--output",
        metavar="PATH",
        help="Save results as JSON (e.g. results.json).",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("APIFY_API_TOKEN"),
        help="Apify API token (default: $APIFY_API_TOKEN).",
    )
    args = parser.parse_args()

    if not args.token:
        print("Error: Apify API token required.\n"
              "  export APIFY_API_TOKEN='your_token'  or  --token YOUR_TOKEN")
        sys.exit(1)

    urls = list(args.urls or [])
    if args.file:
        with open(args.file) as f:
            for line in f:
                urls += [u.strip() for u in line.split(",") if u.strip()]

    if not urls:
        parser.print_help()
        sys.exit(1)

    results = scrape_profiles(urls, args.token)
    print_results(results)

    if args.output:
        with open(args.output, "w") as f:
            json.dump(results, f, indent=2)
        print(f"Results saved to {args.output}")


if __name__ == "__main__":
    main()
