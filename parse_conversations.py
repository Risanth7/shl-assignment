import os
import glob
import json
import re

def parse_markdown_table_row(row):
    # | 1 | Occupational Personality Questionnaire OPQ32r | P | Personality & Behavior | 25 minutes | English International, French (Canada), Portuguese, Chinese Simplified _(+35 more)_ | <https://www.shl.com/products/product-catalog/view/occupational-personality-questionnaire-opq32r/> |
    cols = [c.strip() for c in row.split('|')[1:-1]]
    if len(cols) >= 7 and cols[0].isdigit():
        url_match = re.search(r'<(https?://[^>]+)>', cols[6])
        url = url_match.group(1) if url_match else cols[6]
        return {
            "name": cols[1],
            "test_type": cols[2],
            "keys": cols[3],
            "duration": cols[4],
            "languages": cols[5].replace('_', '').strip(),
            "url": url,
            "description": f"{cols[1]} - {cols[3]} ({cols[2]}). Duration: {cols[4]}. Languages: {cols[5]}"
        }
    return None

def main():
    product_dict = {}
    md_files = glob.glob('sample_conversations/GenAI_SampleConversations/*.md')
    
    for file_path in md_files:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
            for line in lines:
                if line.strip().startswith('|') and not line.strip().startswith('|---'):
                    product = parse_markdown_table_row(line.strip())
                    if product:
                        product_dict[product['name']] = product

    catalog = list(product_dict.values())
    print(f"Extracted {len(catalog)} unique products from conversations.")
    
    with open('catalog.json', 'w', encoding='utf-8') as f:
        json.dump(catalog, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
