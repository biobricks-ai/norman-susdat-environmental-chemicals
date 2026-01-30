import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import re
import os
import sys

def clean_column_name(col):
    col = str(col).lower()
    col = re.sub(r'[^a-z0-9]+', '_', col)
    col = col.strip('_')
    return col

def deduplicate_columns(columns):
    counts = {}
    new_columns = []
    for col in columns:
        if col in counts:
            counts[col] += 1
            new_columns.append(f"{col}_{counts[col]}")
        else:
            counts[col] = 0
            new_columns.append(col)
    return new_columns

def main():
    input_path = "download/susdat.csv"
    output_path = "brick/data.parquet"
    
    try:
        df = pd.read_csv(input_path, low_memory=False)
    except Exception as e:
        print(f"Error reading CSV with comma: {e}")
        try:
            df = pd.read_csv(input_path, sep=';', low_memory=False)
        except Exception as e2:
            print(f"Error reading CSV with semicolon: {e2}")
            sys.exit(1)

    # Clean column names
    cleaned_cols = [clean_column_name(c) for c in df.columns]
    # Deduplicate
    df.columns = deduplicate_columns(cleaned_cols)
    
    # Identify SMILES column
    # Preference for "smiles" or "std_smiles"
    smiles_col = None
    if 'smiles' in df.columns:
        smiles_col = 'smiles'
    else:
        # search
        for col in df.columns:
            if 'smiles' in col:
                smiles_col = col
                break
            
    if smiles_col:
        print(f"Found SMILES column: {smiles_col}")
        if smiles_col != 'smiles':
            df.rename(columns={smiles_col: 'smiles'}, inplace=True)
    else:
        print("Warning: No SMILES column found.")

    # Convert object columns to string
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].astype(str)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    try:
        table = pa.Table.from_pandas(df)
        pq.write_table(table, output_path)
        print(f"Saved parquet to {output_path} with shape {df.shape}")
    except Exception as e:
        print(f"Error writing parquet: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
