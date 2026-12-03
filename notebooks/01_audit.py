# %% [markdown]
# # Milestone 0 — Dataset Selection & Quality Audit
# **Zeth Tang · CS133 · Fall 2026**
#
# | Item | Value |
# |---|---|
# | Dataset | Google Play Store Apps |
# | Source | https://www.kaggle.com/datasets/gauthamp10/google-playstore-apps |
# | License | DbCL-1.0 (Database Contents License, as reported by the Kaggle API) |
# | Collection method | Web-scraped from the public Google Play Store listing pages by the dataset author |
# | Snapshot | Scraped 15–16 June 2021 (see `Scraped Time`) |
# | Retrieved | 3 Dec 2026 via the Kaggle API |
#
# **Why this dataset (and not Apple's):** the Apple App Store dataset has no installs field, only rating
# count, which measures who left a review rather than who downloaded. Google Play gives one consistent
# demand measure (installs) for every app, plus real app-level monetization flags (`Ad Supported`,
# `In App Purchases`), so no invented "ad-spend" proxy is needed.

# %%
import pandas as pd, numpy as np
pd.set_option('display.width', 160, 'display.max_columns', 30)

raw = pd.read_parquet('../data/raw/google_play_raw.parquet')   # parquet copy of Google-Playstore.csv (faster load)
print(f"Rows: {raw.shape[0]:,}   Columns: {raw.shape[1]}")

# %% [markdown]
# ## Data dictionary

# %%
meaning = {
 'App Name': ('Display name of the app', '—'),
 'App Id': ('Unique package name (primary key)', '—'),
 'Category': ('Store category (48 values)', '—'),
 'Rating': ('Average user star rating', 'stars 1–5; 0 = no ratings yet'),
 'Rating Count': ('Number of user ratings', 'count'),
 'Installs': ('Install bucket shown on the store, e.g. "10,000+"', 'ordinal range'),
 'Minimum Installs': ('Numeric lower bound of the install bucket', 'installs'),
 'Maximum Installs': ('Finer install count reported by the scraper (not rounded)', 'installs'),
 'Free': ('True if the app costs nothing to download', 'bool'),
 'Price': ('Download price', 'currency units'),
 'Currency': ('Price currency', 'ISO code'),
 'Size': ('Download size', 'k / M / G suffix, or "Varies with device"'),
 'Minimum Android': ('Minimum Android version required', 'text'),
 'Developer Id': ('Developer account name', 'text'),
 'Developer Website': ('Developer website URL', 'URL'),
 'Developer Email': ('Developer contact email (personal data)', 'email'),
 'Released': ('Release date', 'date text'),
 'Last Updated': ('Last update date', 'date text'),
 'Content Rating': ('Age rating (Everyone, Teen, …)', 'category'),
 'Privacy Policy': ('Privacy-policy URL', 'URL'),
 'Ad Supported': ('App shows ads', 'bool'),
 'In App Purchases': ('App sells in-app purchases', 'bool'),
 'Editors Choice': ("Featured as Editors' Choice", 'bool'),
 'Scraped Time': ('Timestamp when the listing was scraped', 'datetime'),
}
dd = pd.DataFrame({
    'dtype': raw.dtypes.astype(str),
    'meaning': [meaning[c][0] for c in raw.columns],
    'units': [meaning[c][1] for c in raw.columns],
    'missing': raw.isna().sum(),
    'missing_%': (raw.isna().mean()*100).round(2),
    'unique': raw.nunique(),
})
dd

# %% [markdown]
# ## Quality audit

# %%
audit = {
    'Rows': len(raw),
    'Columns': raw.shape[1],
    'Numeric columns': raw.select_dtypes('number').shape[1],
    'Boolean columns': raw.select_dtypes('bool').shape[1],
    'Text columns': raw.select_dtypes(exclude=['number','bool']).shape[1],
    'Exact duplicate rows': int(raw.duplicated().sum()),
    'Duplicate App Id': int(raw['App Id'].duplicated().sum()),
    'Duplicate App Name (case-insensitive, different apps)': int(raw['App Name'].str.lower().duplicated().sum()),
    'Missing Installs bucket': int(raw['Installs'].isna().sum()),
    'Rating missing': int(raw['Rating'].isna().sum()),
    'Rating == 0 (never rated)': int((raw['Rating'] == 0).sum()),
    'Free == False but Price == 0': int(((~raw['Free']) & (raw['Price'] == 0)).sum()),
    'Currency not USD': int((raw['Currency'] != 'USD').sum()),
    'Size = "Varies with device"': int((raw['Size'] == 'Varies with device').sum()),
}
pd.Series(audit, name='value').to_frame()

# %% [markdown]
# ### Installs are buckets, not counts
# `Installs` is a range label ("10,000+"). It must be treated as an **ordinal** variable, never as an exact number.

# %%
order = raw.drop_duplicates('Installs').dropna(subset=['Installs']).sort_values('Minimum Installs')['Installs']
raw['Installs'].value_counts().reindex(order).to_frame('apps')

# %% [markdown]
# ### Skew and outliers

# %%
num = raw[['Rating', 'Rating Count', 'Maximum Installs', 'Price']]
desc = num.describe(percentiles=[.25, .5, .75, .99]).T
desc['skew'] = num.skew()
desc.round(2)

# %% [markdown]
# ### Monetization flags (the variables that replace "ad spend")

# %%
pd.crosstab(raw['Ad Supported'], raw['In App Purchases'], margins=True)

# %%
raw['Free'].value_counts().to_frame('apps')

# %% [markdown]
# ## Obvious problems found
# 1. **Installs are bucketed** (22 ranges) — ordinal, not continuous. 107 apps have no bucket at all.
# 2. **Extreme skew**: `Maximum Installs` skew ≈ 300 and `Rating Count` skew ≈ 425 — a handful of apps (e.g. Google's own) dominate any mean. Medians and rank-based tests are required.
# 3. **`Rating == 0` means "not rated"**, not a zero-star score (≈1.06M apps). Treating 0 as a score would drag averages down.
# 4. **Inconsistent paid flag**: 135 apps are `Free == False` but `Price == 0`; they also have missing currency/installs — scraping errors.
# 5. **Currency "XXX"** (1,236 free apps) and a few non-USD prices — irrelevant for free apps, minor for paid ones.
# 6. **Personal data**: `Developer Email`, `Developer Website`, `Developer Id` identify individuals; they are not needed for the question and will be dropped (ethics).
# 7. **Snapshot bias**: one scrape in June 2021 of apps *still listed* at that time — removed apps are missing (survivorship).
# 8. **Imbalance**: only ~2% of apps are paid, and categories range from 241k (Education) to 2.9k (Comics) apps.
# 9. No exact duplicates and no duplicate `App Id`; ~161k shared names are different apps (different package IDs), so they are kept.
