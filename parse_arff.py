"""
Simple ARFF parser for PROMISE_exp dataset
"""

import pandas as pd
import re

def parse_promise_arff(filepath):
    """Parse PROMISE_exp ARFF file to DataFrame"""

    data = []
    in_data_section = False

    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            line = line.strip()

            # Check if we've reached the data section
            if line.startswith('@DATA'):
                in_data_section = True
                continue

            # Skip comments and attribute definitions
            if not in_data_section or line.startswith('%') or not line:
                continue

            # Parse data line: ProjectID,'RequirementText',Class
            # Use regex to handle quotes properly
            match = re.match(r"(\d+),'(.+)',(\w+)", line)
            if match:
                project_id = int(match.group(1))
                requirement_text = match.group(2)
                class_label = match.group(3)

                data.append({
                    'ProjectID': project_id,
                    'RequirementText': requirement_text,
                    'class': class_label
                })

    df = pd.DataFrame(data)
    return df


if __name__ == "__main__":
    print("Parsing PROMISE_exp ARFF file...")

    arff_path = 'data/PROMISE_exp.arff'
    csv_path = 'data/PROMISE_exp.csv'

    try:
        # Parse ARFF
        df = parse_promise_arff(arff_path)

        print(f"✓ Parsed {len(df)} requirements")
        print(f"\nColumns: {list(df.columns)}")
        print(f"\nClass distribution:")
        print(df['class'].value_counts())

        # Save to CSV
        df.to_csv(csv_path, index=False)
        print(f"\n✓ Saved to: {csv_path}")

        # Show sample
        print(f"\nSample requirements:")
        print(df.head(3))

    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
