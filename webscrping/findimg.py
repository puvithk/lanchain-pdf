import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import datetime

# Load the CSV into a DataFrame
df = pd.read_csv("webscrping/plants_data.csv")

# Define columns for new information if they don't already exist
if 'Family' not in df.columns:
    df['Family'] = ''
if 'Scientific Name' not in df.columns:
    df['Scientific Name'] = ''
if 'Country' not in df.columns:
    df['Country'] = ''
if 'Uses' not in df.columns:
    df['Uses'] = ''

# Function to scrape data
def scrape_data(url):
    response = requests.get(url)
    soup = BeautifulSoup(response.content, 'html.parser')

    try:
        family = soup.find("p", string="Family:").find_next('a').text
    except Exception:
        family = "Not found"
    
    try:
        scientific_name = soup.find("p", string="Scientific Name:").find_next('a').text
    except Exception:
        scientific_name = "Not found"
    
    try:
        country = soup.find("p", string="Country:").find_next('a').text
    except Exception:
        country = "Not found"
    
    try:
        uses = soup.find("p", string="Uses:").find_next('a').text
    except Exception:
        uses = "Not found"
    
    return family, scientific_name, country, uses

# Loop through each row and scrape data, skipping already processed rows
for index, row in df.iterrows():
    if pd.notna(df.at[index, 'Family']) and df.at[index, 'Family'] != '':
        # Skip already processed rows
        continue
    
    url = row['Herbarium Image and Uses']
    print(f"Started: {url} at {datetime.now()}")
    
    try:
        family, scientific_name, country, uses = scrape_data(url)
        df.at[index, 'Family'] = f'{family}    Name :  {df.at[index , "Name of the Plant"]}'
        df.at[index, 'Scientific Name'] = scientific_name
        df.at[index, 'Country'] = country
        df.at[index, 'Uses'] = uses
        
        # Save the DataFrame after each iteration
        df.to_csv("webscrping/updated_excel_file.csv", index=False)
        print(f"Ended: {url} at {datetime.now()} - Saved progress.")
    
    except Exception as e:
        print(f"Error processing {url} at index {index}: {e}")
        break  # Break if there's an error

print("Scraping complete or interrupted. Data saved to updated_excel_file.csv.")
