import pandas as pd # pyright: ignore[reportMissingModuleSource]
import requests # pyright: ignore[reportMissingModuleSource]
import os
from dotenv import load_dotenv  
from pathlib import Path

load_dotenv(Path(__file__).parent.parent / ".env")
#path(__file__) is this file itself, and parent.parents  equals > src > project root

def extract_listings():
    url = "https://api.rentcast.io/v1/listings/rental/long-term"
    headers = {'X-API-KEY' : os.getenv('RENTCAST_API_KEY')}
    params = {'city' : 'Atlanta', 'state' : 'GA' , 'status' : 'Active' , 'limit' : 500} 
    response = requests.get(url, headers=headers, params=params)
    if response.status_code != 200:
        print(f"Error : {response.status_code}")
        print(f"Response : {response.text}")
        return None
    data = response.json()
    df = pd.DataFrame(data)
    return df
   

if __name__ == "__main__":
    df = pd.read_csv('data/listings.csv')
    print(f"Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"Head: {df.head()}")