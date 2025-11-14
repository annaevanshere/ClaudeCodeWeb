# SERP Analysis: B2B databáze (Czech Republic)

This project contains a comprehensive SERP analysis for the keyword "B2B databáze" in Czech Republic.

## Project Structure

```
serp-analysis-b2b-databaze/
├── serp-overview.json          # SERP results overview (15 organic + 5 paid)
├── scraper.py                  # Playwright-based web scraper
├── requirements.txt            # Python dependencies
├── organic/                    # Scraped content from organic results
├── paid/                       # Scraped content from paid results
└── analysis/                   # Analysis reports and summaries
```

## Setup Instructions

### 1. Install Python Dependencies

```bash
# Navigate to the project directory
cd serp-analysis-b2b-databaze

# Install required packages
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Run the Scraper

```bash
python scraper.py
```

The scraper will:
- Read URLs from `serp-overview.json`
- Scrape all 15 organic results
- Scrape all 5 paid results
- Save content as both JSON (structured data) and TXT (readable text)
- Generate a scraping summary report

### 3. Review Results

After scraping completes:
- **Organic results**: Check `organic/` folder
- **Paid results**: Check `paid/` folder
- **Summary**: Check `analysis/scraping-summary.json`

## Features

### Anti-Bot Protection Bypass
- Uses Playwright (real browser automation)
- Realistic user agent and headers
- Czech locale and timezone settings
- Network idle wait for dynamic content
- Retry logic with exponential backoff

### SEO Data Extraction
For each URL, the scraper extracts:
- Page title
- Meta description
- All H1, H2, H3 headings
- Full body text content
- Word count
- Internal and external links (counts + samples)

### Error Handling
- 3 retry attempts per URL
- Exponential backoff (2s, 4s, 8s)
- Graceful failure logging
- Continue scraping even if some URLs fail

## Expected Runtime

- ~2-3 minutes per URL (including wait times)
- Total: ~40-60 minutes for all 20 URLs
- Progress is shown in real-time

## Troubleshooting

### Playwright Installation Issues
```bash
# If chromium install fails, try:
playwright install-deps chromium
playwright install chromium
```

### Still Getting Blocked?
Some websites have aggressive anti-bot protections. If scraping fails:
1. The script will retry 3 times automatically
2. Failed URLs will be logged in the summary
3. You may need to manually scrape those specific URLs

### Python Version
Requires Python 3.8 or higher
```bash
python --version  # Should be 3.8+
```

## Next Steps

After scraping completes, the analysis phase will:
1. Analyze SEO elements from each page
2. Identify patterns across top-ranking content
3. Compare organic vs paid result strategies
4. Generate comprehensive SEO recommendations
