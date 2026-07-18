from pathlib import Path

# Root folder -> Online-Retail-Analytics
ROOT_DIR = Path(__file__).resolve().parent.parent

# Data folder
DATA_DIR = ROOT_DIR / "data" / "processed"

# Dataset paths
ONLINE_RETAIL = DATA_DIR / "online_retail_cleaned.csv"
FEATURE_DATA = DATA_DIR / "online_retail_feature.csv"
CUSTOMER_RFM = DATA_DIR / "customer_rfm.csv"
INVENTORY_DATA = DATA_DIR / "product_inventory.csv"