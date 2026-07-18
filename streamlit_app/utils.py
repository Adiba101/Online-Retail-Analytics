from pathlib import Path
import gdown

# Root folder
ROOT_DIR = Path(__file__).resolve().parent.parent

# Data folder
DATA_DIR = ROOT_DIR / "data" / "processed"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# Dataset paths
ONLINE_RETAIL = DATA_DIR / "online_retail_cleaned.csv"
FEATURE_DATA = DATA_DIR / "online_retail_feature.csv"
CUSTOMER_RFM = DATA_DIR / "customer_rfm.csv"
INVENTORY_DATA = DATA_DIR / "product_inventory.csv"

# Google Drive file IDs
ONLINE_RETAIL_ID = "1msIemXD__js-OH5pivqTZ2glhRQybB6B"
FEATURE_DATA_ID = "1vdBJJFvVYnrX7hIrVlFfIFG9sDlKuEdT"


def download_file(file_id, output_path):
    if not output_path.exists():
        url = f"https://drive.google.com/uc?id={file_id}"
        gdown.download(url, str(output_path), quiet=False)


# Download datasets automatically if missing
download_file(ONLINE_RETAIL_ID, ONLINE_RETAIL)
download_file(FEATURE_DATA_ID, FEATURE_DATA)