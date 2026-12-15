# -*- coding: utf-8 -*-
"""
Created on Mon Dec  7 19:54:27 2026

@author: newto
"""

import pandas as pd
import numpy as np
import zipcodes

df = pd.read_csv('../NABCEPData_WebSearchLookupComplete_19November2026.csv')


# In[]:
    
#=============== COUNTRIES CLEANUP =============#

if 'Country' in df.columns:
    countries_unique_before = df["Country"].unique()
    print('countries_unique_before: ', countries_unique_before)
    
    # Standardize country names
    df["Country"] = df["Country"].replace([
        'America', 
        'United States', 
        'Location: Dublin, OH 43016', 
        'Location: Milpitas, CA 95035', 
        'Location: Palm, PA 18070', 
        'N.A.', 
        'Usa', 
        'USE', 
        'united states'
        ], 'USA')
    
    # Drop rows with countries that aren't USA
    not_usa = df[df["Country"] != 'USA'].index
    df = df.drop(not_usa)

  
#=============== STATES CLEANUP =============#

STATE_CODES = [
    "AK", "AL", "AR", "AZ", "CA", "CO", "CT", "DC", "DE", "FL", "GA",
    "HI", "IA", "ID", "IL", "IN", "KS", "KY", "LA", "MA", "MD",
    "ME", "MI", "MN", "MO", "MS", "MT", "NC", "ND", "NE", "NH",
    "NJ", "NM", "NV", "NY", "OH", "OK", "OR", "PA", "RI", "SC",
    "SD", "TN", "TX", "UT", "VA", "VT", "WA", "WI", "WV", "WY",
]
    
if "State" in df.columns:
    # Standardize: str"ip whitespace, change to uppercase, treat blanks as na
    df["State"] = (
        df["State"]
        .astype("string")
        .str.strip()
        .str.upper()
        .replace("", pd.NA)
    )
    # Check for invalid states
    valid_states = set(STATE_CODES)
    #Create boolean series where invalid = True for states that should be dropped
    invalid = df[~df["State"].isin(valid_states)].index
    # Drop rows with invalid states
    df = df.drop(invalid)

    
#=============== EXPIRED LICENSES REMOVAL =============#

# Convert ExpirationDate column to datetime object
df["ExpirationDate"] = pd.to_datetime(df["ExpirationDate"], format='%m/%d/%y')
df.dtypes
# Create reference date
ref_date = pd.to_datetime('10/1/26', format="%m/%d/%y")
# Compare Expiration Dates to reference date, drop rows with expired dates
expired = df[df["ExpirationDate"] < ref_date].index
df = df.drop(expired)

    
#=============== ZIP CLEANUP =============#

if "ZIP" in df.columns:
    # Convert zips to strings; preserve leading zeroes
    df["ZIP"] = df["ZIP"].astype(int).astype(str).str.strip().str.zfill(5)

    # Function to check for invalid zips
    def check_state_zip(row):
        state = str(row["State"]).strip().upper()
        zipcode = row["ZIP"][:5]
    
        try:
            matches = zipcodes.matching(zipcode)
    
            if not matches:
                return "Invalid ZIP"
    
            actual_state = matches[0]["state"]
    
            if state != actual_state:
                return f"Mismatch: ZIP belongs to {actual_state}"
    
            return "OK"
    
        except (ValueError, TypeError, IndexError):
            return "Invalid ZIP"
    df["ZIP_Check"] = df.apply(check_state_zip, axis=1)
    
    # Create a separate DataFrame with flagged rows
    flagged_zips = df[df["ZIP_Check"] != "OK"].copy()
    
    #Fix invalid zips; leave mismatched zips alone because no consistent explanations
    invalid_zips = [
        {'index': 13, 'zip': '24590'},
        {'index': 459, 'zip': '08852'},
        {'index': 808, 'zip': '70471'},
        {'index': 815, 'zip': '06878'},
        {'index': 865, 'zip': '21405'},
        {'index': 1240, 'zip': '24590'},
        {'index': 1620, 'zip': '60543'},
        {'index': 2065, 'zip': '33755'},
        {'index': 2292, 'zip': '40390'},
        {'index': 2384, 'zip': '23936'},
        {'index': 3238, 'zip': '95120'},
        {'index': 3314, 'zip': '11378'},
        {'index': 3499, 'zip': '60538'},
        {'index': 4280, 'zip': '18940'},
        {'index': 4771, 'zip': '94706'},
        {'index': 6293, 'zip': '94952'},
        {'index': 6330, 'zip': '21405'},
        ]
    for item in invalid_zips:
        if item['index'] in df.index:
            df.loc[item['index'], 'ZIP'] = item['zip']
        else:
            print(f"Index {item['index']} not found")

# Add in Lat Long coordinates for zip codes

            
# ============= FINAL DATA CHECKS ==============#

# Check any weird country codes:
countries_unique_after = df["Country"].unique()
print('countries_unique_after: ', countries_unique_after)

# Double check for invalid zip codes
df["ZIP_Check_2"] = df.apply(check_state_zip, axis=1)
flagged_zips_after = df[df["ZIP_Check_2"] != "OK"].copy()

# In[]:
    
# Function for creating new columns with lat/long coordinates
def create_coordinates(zip):
    result = zipcodes.matching(str(zip).zfill(5))

    if result:
        return pd.Series({
            'latitude': result[0]['lat'],
            'longitude': result[0]['long']
        })

    return pd.Series({
        'latitude': None,
        'longitude': None
    })

# Apply function to each ZIP code
df[['latitude', 'longitude']] = df['ZIP'].apply(create_coordinates)
    
# In[]:

# Export clean data to a csv file
#df.to_csv('nabcep_alldata_clean_dec2026.csv', index=False)
# Remove dup people? - depends on what map I'm making, because one person can have multiple license types

        



# In[]: