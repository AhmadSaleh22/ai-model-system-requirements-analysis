"""
Script to download the PROMISE_exp dataset
"""

import os
import urllib.request
import pandas as pd
from scipy.io import arff

# Dataset URL
PROMISE_EXP_URL = "https://raw.githubusercontent.com/AleksandarMitrevski/se-requirements-classification/master/0-datasets/PROMISE_exp/PROMISE_exp.arff"

def download_promise_exp():
    """Download and convert PROMISE_exp dataset to CSV"""

    data_dir = "data"
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    arff_path = os.path.join(data_dir, "PROMISE_exp.arff")
    csv_path = os.path.join(data_dir, "PROMISE_exp.csv")

    # Check if already exists
    if os.path.exists(csv_path):
        print(f"✓ Dataset already exists at: {csv_path}")
        df = pd.read_csv(csv_path)
        print(f"  Total requirements: {len(df)}")
        print(f"  Columns: {list(df.columns)}")
        return csv_path

    print("Downloading PROMISE_exp dataset...")
    print(f"URL: {PROMISE_EXP_URL}")

    try:
        # Download ARFF file
        urllib.request.urlretrieve(PROMISE_EXP_URL, arff_path)
        print(f"✓ Downloaded to: {arff_path}")

        # Load ARFF and convert to CSV
        print("Converting ARFF to CSV...")
        data, meta = arff.loadarff(arff_path)
        df = pd.DataFrame(data)

        # Decode byte strings to normal strings
        for col in df.columns:
            if df[col].dtype == 'object':
                try:
                    df[col] = df[col].str.decode('utf-8')
                except:
                    pass

        # Save as CSV
        df.to_csv(csv_path, index=False)
        print(f"✓ Saved to: {csv_path}")

        # Print dataset info
        print("\nDataset Information:")
        print(f"  Total requirements: {len(df)}")
        print(f"  Columns: {list(df.columns)}")

        if 'class' in df.columns:
            print("\nClass distribution:")
            print(df['class'].value_counts())

        # Clean up ARFF file
        if os.path.exists(arff_path):
            os.remove(arff_path)

        return csv_path

    except Exception as e:
        print(f"✗ Error downloading dataset: {e}")
        print("\nManual download instructions:")
        print("1. Go to: https://github.com/AleksandarMitrevski/se-requirements-classification")
        print("2. Download: 0-datasets/PROMISE_exp/PROMISE_exp.arff")
        print("3. Place in: data/PROMISE_exp.arff")
        print("4. Run this script again to convert to CSV")
        return None


if __name__ == "__main__":
    print("=" * 60)
    print("PROMISE_exp Dataset Downloader")
    print("=" * 60)
    print()

    result = download_promise_exp()

    if result:
        print("\n" + "=" * 60)
        print("✓ Download successful!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Train models: python train_models.py")
        print("3. Launch app: python app.py")
    else:
        print("\n" + "=" * 60)
        print("✗ Download failed. Please download manually.")
        print("=" * 60)
