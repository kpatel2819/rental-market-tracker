import pandas as pd 

def transform_listings(df : pd.DataFrame) -> pd.DataFrame:
   df = df.rename(columns={
      'id' : 'listing_id',
      'zipCode' : 'zip_code',
      'propertyType' : 'property_type',
      'lotSize' : 'lot_size',
      'daysOnMarket' : 'days_on_market',
      'formattedAddress' : 'formatted_address',
      'squareFootage' : 'square_footage',
      'listedDate' : 'listed_date',
      'createdDate' : 'created_date',
      })
   
   
   df = df.drop_duplicates(subset=['listing_id'])
   df = df.fillna({'formatted_address' : 'Unknown', 'city' : 'Unknown', 'county' : 'Unknown'})
   df['price'] = pd.to_numeric(df['price'], errors = 'coerce')
   df['bedrooms'] = pd.to_numeric(df['bedrooms'], errors = 'coerce')
   df['square_footage'] = pd.to_numeric(df['square_footage'], errors = 'coerce')
   df['bathrooms'] = pd.to_numeric(df['bathrooms'], errors = 'coerce')
   df = df.dropna(subset=['price', 'square_footage'])
   df['price_per_sqft'] = df['price'] / df['square_footage']
   df = df[['listing_id', 'formatted_address', 'city', 'state', 'county', 
          'zip_code', 'property_type', 'bedrooms', 'bathrooms', 
          'square_footage', 'lot_size', 'status', 'price', 
          'price_per_sqft', 'latitude', 'longitude']]
   return df


if __name__ == '__main__':
   df = pd.read_csv('data/listings.csv')
   clean_df = transform_listings(df)
   print(clean_df.head())
   print(f"shape: {clean_df.shape}")
   print(f"columns: {clean_df.columns.tolist()}")
   print(f"null: {clean_df.isna().sum()}")   