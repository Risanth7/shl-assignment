import requests
from bs4 import BeautifulSoup
import json
import time
import concurrent.futures

BASE_URL = "https://www.shl.com/products/product-catalog/"
CATALOG_URL = BASE_URL + "?type=1&start={}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

def get_product_list(start_idx):
    print(f"Scraping starting at {start_idx}...")
    url = CATALOG_URL.format(start_idx)
    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        if response.status_code != 200:
            print(f"Failed to fetch starting at {start_idx}: Status {response.status_code}")
            return []
    except Exception as e:
        print(f"Request error starting at {start_idx}: {e}")
        return []
    
    soup = BeautifulSoup(response.text, 'html.parser')
    rows = soup.select('.product-catalog__results-row')
    products = []
    
    for row in rows:
        title_tag = row.select_one('.product-catalog__results-row-title a')
        if not title_tag:
            continue
            
        name = title_tag.get_text(strip=True)
        url = title_tag.get('href')
        if not url.startswith('http'):
            url = "https://www.shl.com" + url
            
        type_tags = row.select('.product-catalog__results-row-type-label')
        test_types = [t.get_text(strip=True) for t in type_tags]
        
        products.append({
            "name": name,
            "url": url,
            "test_types": test_types
        })
    
    return products

def get_product_details(product):
    print(f"Scraping details for {product['name']}...")
    try:
        response = requests.get(product['url'], headers=HEADERS, timeout=30)
        if response.status_code != 200:
            return product
            
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Try to find description - usually in a div or p after a header
        desc_section = soup.find('h3', string=lambda s: s and 'Description' in s)
        if desc_section:
            desc_p = desc_section.find_next('p')
            if desc_p:
                product['description'] = desc_p.get_text(strip=True)
        else:
            # Fallback: look for the first significant paragraph or specific containers
            main_content = soup.find('div', class_='cms-content')
            if main_content:
                product['description'] = main_content.get_text(strip=True)[:1000] # Limit size
        
        # Try to find duration/languages if available
        # These are often in tables or lists
        details_list = soup.select('.product-details-list__item')
        for item in details_list:
            label = item.select_one('.product-details-list__label')
            value = item.select_one('.product-details-list__value')
            if label and value:
                key = label.get_text(strip=True).lower().replace(' ', '_')
                product[key] = value.get_text(strip=True)
                
    except Exception as e:
        print(f"Error scraping {product['name']}: {e}")
        
    return product

def main():
    all_products = []
    # Step 1: Get all products from list pages (about 384 products total / 12 per page = 32 pages)
    for start_idx in range(0, 400, 12):
        products = get_product_list(start_idx)
        if not products:
            break
        all_products.extend(products)
        time.sleep(0.5) # Be nice
    
    print(f"Found {len(all_products)} products. Fetching details...")
    
    # Step 2: Fetch details concurrently
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        all_products = list(executor.map(get_product_details, all_products))
    
    with open('catalog.json', 'w', encoding='utf-8') as f:
        json.dump(all_products, f, indent=2, ensure_ascii=False)
    
    print(f"Done! Saved {len(all_products)} products to catalog.json")

if __name__ == "__main__":
    main()
