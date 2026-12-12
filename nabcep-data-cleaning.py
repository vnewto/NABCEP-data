# -*- coding: utf-8 -*-
"""
Created on Mon Dec  7 19:54:27 2026

@author: newto
"""

import pandas as pd

df = pd.read_csv('../NABCEPData_WebSearchLookupComplete_19November2026.csv')


# In[]:
    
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


# In[]:
    
#=============== CITY CLEANUP =============#
if "City" in df.columns:
    df["City"] = (
        df["City"]
        .astype("string")
        .str.strip()
        .str.upper()
        )
    replace_city = {
        "N, PINELLAS PARK": 'PINELLAS PARK', 
        'HILDALE,': 'HILDALE', 
        'O`FALLON': 'OFALLON',
        '13045 SW 262ND TERR': 'HOMESTEAD',
        '1875 W 56 ST APT. 403': 'HIALEAH',
        'APT 1': 'WASHINGTON',
        '11255 SW 227TH STREET': 'MIAMI',
        'CARNEGIE / PITTSBURGH': 'CARNEGIE',
        'RENO, CARSON CITY': 'WASHOE VALLEY',
        'GAINESVILLE,': 'GAINESVILLE',
        'ATHENS & MADISON': 'HULL',
        }
    df["City"] = df["City"].replace(replace_city)
    # Standardize all New York names
    # Check any where both state and city need to be fixed
    # Any with city then state where state is correct in State column - use regex pattern to fix

# City Quality Check
import re

col_names = ["State", "City", "FirstName", "MiddleName", "LastName", "Suffix"]

# Allowed: letters, spaces, hyphens, apostrophes, periods (e.g. "Jr.", "O'Brien", "Mary-Jane")
ALLOWED_PATTERN = re.compile(r"^[A-Za-z\s\-'.]*$")

# Flags specific problem types for easier triage
DIGIT_PATTERN = re.compile(r"\d")
REPEATED_PUNCT = re.compile(r"[\-'.]{2,}")          # e.g. "--", "''"
MULTI_SPACE = re.compile(r"\s{2,}")
LEADING_TRAILING_SPACE = re.compile(r"^\s|\s$")

def flag_column(df, col):
    """Return a DataFrame of flagged rows for one column, with a reason."""
    if col not in df.columns:
        print(f"Column '{col}' not found in df — skipping.")
        return pd.DataFrame()

    s = df[col].astype("string")
    non_null = s.notna()

    reasons = pd.Series([[] for _ in range(len(df))], index=df.index)

    has_digit = non_null & s.str.contains(DIGIT_PATTERN, na=False)
    has_bad_char = non_null & ~s.str.match(ALLOWED_PATTERN, na=False)
    has_repeated_punct = non_null & s.str.contains(REPEATED_PUNCT, na=False)
    has_multi_space = non_null & s.str.contains(MULTI_SPACE, na=False)
    has_edge_space = non_null & s.str.contains(LEADING_TRAILING_SPACE, na=False)

    for idx in df.index[has_digit]:
        reasons[idx].append("contains digit")
    for idx in df.index[has_bad_char]:
        reasons[idx].append("contains disallowed character")
    for idx in df.index[has_repeated_punct]:
        reasons[idx].append("repeated punctuation")
    for idx in df.index[has_multi_space]:
        reasons[idx].append("multiple consecutive spaces")
    for idx in df.index[has_edge_space]:
        reasons[idx].append("leading/trailing whitespace")

    flagged_mask = reasons.apply(len).gt(0)
    result = df.loc[flagged_mask, [col]].copy()
    result["reason"] = reasons[flagged_mask].apply(", ".join)
    return result


# Run across all target columns and print results
for col in col_names:
    flagged = flag_column(df, col)
    print(f"\n--- {col}: {len(flagged)} flagged value(s) ---")
    if len(flagged):
        print(flagged.to_string())
    
# In[]:    
# City AND State Cleanup
# Fix WA to DC when listed as District of Columbia for city
replace_loc1 = {"WA": "DC", "DISTRICT OF COLUMBIA": "WASHINGTON"} # index??
replace_loc2 = {"CA": "UT", "DRAPER, UT": "DRAPER"} #1537


   

#=============== ZIP CLEANUP =============#


#=============== Remove Irrelevant Licenses =============#

# Remove dup people? - depends on what map I'm making, because one person can have multiple license types


    

        
# In[]:
            
# In[]: