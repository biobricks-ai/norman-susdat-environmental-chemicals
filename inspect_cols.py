import pandas as pd
df = pd.read_parquet("brick/data.parquet")
print(df.columns.tolist())
