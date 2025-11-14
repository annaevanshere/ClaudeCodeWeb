#!/usr/bin/env python3
"""
SERP Content Scraper for B2B databáze Analysis
Uses Playwright to scrape content from organic and paid search results
"""

import json
import time
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
import re

class SerpScraper:
    def __init__(self, base_dir="serp-analysis-b2b-databaze"):
        self.base_dir = Path(base_dir)
        self.organic_dir = self.base_dir / "organic"
        self.paid_dir = self.base_dir / "paid"
        self.analysis_dir = self.base_dir / "analysis"

        # Ensure directories exist
        self.organic_dir.mkdir(parents=True, exist_ok=True)
        self.paid_dir.mkdir(parents=True, exist_ok=True)
        self.analysis_dir.mkdir(parents=True, exist_ok=True)

    def clean_filename(self, url, position):
        """Create a clean filename from URL and position"""
        # Extract domain from URL
        domain = re.sub(r'https?://(www\.)?', '', url)
        domain = re.sub(r'/.*', '', domain)
        domain = re.sub(r'[^\w\-.]', '_', domain)
        return f"{position:02d}_{domain}"

    def extract_seo_elements(self, page):
        """Extract SEO-relevant elements from the page"""
        try:
            # Get page title
            title = page.title()

            # Get meta description
            meta_desc = page.locator('meta[name="description"]').get_attribute('content')

            # Get all headings
            h1_elements = page.locator('h1').all_text_contents()
            h2_elements = page.locator('h2').all_text_contents()
            h3_elements = page.locator('h3').all_text_contents()

            # Get main body text
            body_text = page.locator('body').inner_text()

            # Count words
            word_count = len(body_text.split())

            # Get links
            internal_links = []
            external_links = []

            links = page.locator('a[href]').all()
            for link in links[:50]:  # Limit to first 50 links to avoid huge lists
                try:
                    href = link.get_attribute('href')
                    if href:
                        if href.startswith('http'):
                            external_links.append(href)
                        else:
                            internal_links.append(href)
                except:
                    pass

            return {
                'title': title,
                'meta_description': meta_desc,
                'h1': h1_elements,
                'h2': h2_elements,
                'h3': h3_elements,
                'body_text': body_text,
                'word_count': word_count,
                'internal_links_count': len(internal_links),
                'external_links_count': len(external_links),
                'internal_links_sample': internal_links[:10],
                'external_links_sample': external_links[:10]
            }
        except Exception as e:
            return {'error': str(e)}

    def scrape_url(self, url, position, result_type='organic', max_retries=3):
        """Scrape a single URL with retry logic"""
        print(f"Scraping {result_type} #{position}: {url}")

        for attempt in range(max_retries):
            try:
                with sync_playwright() as p:
                    # Launch browser with realistic settings
                    browser = p.chromium.launch(
                        headless=True,
                        args=[
                            '--disable-blink-features=AutomationControlled',
                            '--disable-dev-shm-usage',
                            '--no-sandbox'
                        ]
                    )

                    # Create context with realistic user agent and viewport
                    context = browser.new_context(
                        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                        viewport={'width': 1920, 'height': 1080},
                        locale='cs-CZ',
                        timezone_id='Europe/Prague'
                    )

                    # Add extra headers
                    context.set_extra_http_headers({
                        'Accept-Language': 'cs-CZ,cs;q=0.9,en;q=0.8',
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
                    })

                    page = context.new_page()

                    # Navigate to URL with timeout
                    page.goto(url, wait_until='networkidle', timeout=30000)

                    # Wait a bit for dynamic content
                    time.sleep(2)

                    # Extract SEO elements
                    seo_data = self.extract_seo_elements(page)
                    seo_data['url'] = url
                    seo_data['position'] = position
                    seo_data['result_type'] = result_type
                    seo_data['scraped_at'] = time.strftime('%Y-%m-%d %H:%M:%S')

                    # Save data
                    output_dir = self.organic_dir if result_type == 'organic' else self.paid_dir
                    filename = self.clean_filename(url, position)

                    # Save JSON data
                    with open(output_dir / f"{filename}.json", 'w', encoding='utf-8') as f:
                        json.dump(seo_data, f, ensure_ascii=False, indent=2)

                    # Save plain text content
                    with open(output_dir / f"{filename}.txt", 'w', encoding='utf-8') as f:
                        f.write(f"URL: {url}\n")
                        f.write(f"Position: {position}\n")
                        f.write(f"Type: {result_type}\n")
                        f.write(f"Scraped: {seo_data['scraped_at']}\n")
                        f.write("="*80 + "\n\n")
                        f.write(f"TITLE: {seo_data.get('title', 'N/A')}\n\n")
                        f.write(f"META DESCRIPTION: {seo_data.get('meta_description', 'N/A')}\n\n")
                        f.write("="*80 + "\n\n")
                        f.write(seo_data.get('body_text', ''))

                    browser.close()

                    print(f"  ✓ Success! Word count: {seo_data.get('word_count', 0)}")
                    return seo_data

            except PlaywrightTimeout:
                print(f"  ✗ Timeout on attempt {attempt + 1}/{max_retries}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt  # Exponential backoff
                    print(f"  Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
            except Exception as e:
                print(f"  ✗ Error on attempt {attempt + 1}/{max_retries}: {str(e)}")
                if attempt < max_retries - 1:
                    wait_time = 2 ** attempt
                    print(f"  Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)

        # All retries failed
        print(f"  ✗ Failed after {max_retries} attempts")
        return {
            'url': url,
            'position': position,
            'result_type': result_type,
            'error': 'Failed after all retry attempts',
            'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }

    def scrape_all(self):
        """Scrape all URLs from the SERP overview file"""
        # Load SERP data
        with open(self.base_dir / 'serp-overview.json', 'r', encoding='utf-8') as f:
            serp_data = json.load(f)

        results = {
            'organic': [],
            'paid': []
        }

        # Scrape organic results
        print("\n" + "="*80)
        print("SCRAPING ORGANIC RESULTS")
        print("="*80 + "\n")

        for result in serp_data['organic_results']:
            data = self.scrape_url(
                result['url'],
                result['position'],
                result_type='organic'
            )
            results['organic'].append(data)
            time.sleep(2)  # Be polite, wait between requests

        # Scrape paid results
        print("\n" + "="*80)
        print("SCRAPING PAID RESULTS")
        print("="*80 + "\n")

        for result in serp_data['paid_results']:
            data = self.scrape_url(
                result['url'],
                result['position'],
                result_type='paid'
            )
            results['paid'].append(data)
            time.sleep(2)  # Be polite, wait between requests

        # Save summary
        summary = {
            'total_organic': len(results['organic']),
            'total_paid': len(results['paid']),
            'successful_organic': len([r for r in results['organic'] if 'error' not in r]),
            'successful_paid': len([r for r in results['paid'] if 'error' not in r]),
            'failed_organic': len([r for r in results['organic'] if 'error' in r]),
            'failed_paid': len([r for r in results['paid'] if 'error' in r]),
            'scraped_at': time.strftime('%Y-%m-%d %H:%M:%S')
        }

        with open(self.analysis_dir / 'scraping-summary.json', 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)

        print("\n" + "="*80)
        print("SCRAPING COMPLETE")
        print("="*80)
        print(f"Organic: {summary['successful_organic']}/{summary['total_organic']} successful")
        print(f"Paid: {summary['successful_paid']}/{summary['total_paid']} successful")
        print(f"\nResults saved to: {self.base_dir}")

        return results

if __name__ == "__main__":
    scraper = SerpScraper()
    scraper.scrape_all()
