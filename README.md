# LinkedIn Profile Email Finder

Scrapes LinkedIn profiles and finds work email addresses using the [harvestapi/linkedin-profile-scraper](https://apify.com/harvestapi/linkedin-profile-scraper) Apify actor.

## Setup

```bash
pip install -r requirements.txt
export APIFY_API_TOKEN="your_token_here"
```

## Usage

**Pass URLs directly:**
```bash
python main.py --urls "https://www.linkedin.com/in/williamhgates" "https://www.linkedin.com/in/jeffweiner08"
```

**Read from a file (one URL per line):**
```bash
python main.py --file urls.txt
```

**Save results to JSON:**
```bash
python main.py --urls "https://www.linkedin.com/in/williamhgates" --output results.json
```

## Output

```
Name      : Bill Gates
Headline  : Chair, Gates Foundation and Founder, Breakthrough Energy
Role      : Co-chair @ Gates Foundation
Location  : Seattle, Washington, United States
LinkedIn  : https://www.linkedin.com/in/williamhgates
Emails    : bill@gatesfoundation.org
------------------------------------------------------------
```

## Pricing

Powered by Apify — $10 per 1,000 profiles with email search.
