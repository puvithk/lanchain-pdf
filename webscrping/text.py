import requests
from bs4 import BeautifulSoup
import pandas as pd

# Base URL of the website
base_url = 'https://bsi.gov.in/page/en/medicinal-plant-database'

def get_table_data(page_number):
    url = f'{base_url}?page={page_number}'
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Find the table
    table = soup.find('table', {'id': 'selectedColumn'})
    rows = table.find_all('tr')[1:]  # Skip the header row
    
    data = []
    for row in rows:
        cols = row.find_all('td')
        if len(cols) > 0:
            # Extract data from columns
            number = cols[0].text.strip()
            name = cols[1].text.strip()
            family = cols[2].text.strip()
            common_name = cols[3].text.strip()
            herbarium_image_and_uses = cols[4].find('a')['href'] if cols[4].find('a') else ''
            data.append([number, name, family, common_name, herbarium_image_and_uses])
    
    return data

# Number of pages
num_pages = 192
all_data = []

for page in range(1, num_pages + 1):
    print(f'Scraping page {page}')
    page_data = get_table_data(page)
    all_data.extend(page_data)

# Save the data to a CSV file
df = pd.DataFrame(all_data, columns=['Number', 'Name of the Plant', 'Family', 'Common Name', 'Herbarium Image and Uses'])
df.to_csv('plants_data.csv', index=False)

print('Data scraping complete. Saved to plants_data.csv')
