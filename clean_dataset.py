import pandas as pd
import numpy as np

# -------------------------------
# Step 1: Read Dataset
# -------------------------------

columns = [
    "age",
    "sex",
    "cp",
    "trestbps",
    "chol",
    "fbs",
    "restecg",
    "thalach",
    "exang",
    "oldpeak",
    "slope",
    "ca",
    "thal",
    "target"
]

df = pd.read_csv(
    "processed.cleveland.txt",
    header=None,
    names=columns
)

# -------------------------------
# Step 2: Replace ? with NaN
# -------------------------------

df.replace("?", np.nan, inplace=True)

# -------------------------------
# Step 3: Convert Numeric Columns
# -------------------------------

for column in df.columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

# -------------------------------
# Step 4: Fill Missing Values
# -------------------------------

df["ca"] = df["ca"].fillna(df["ca"].median())
df["thal"] = df["thal"].fillna(df["thal"].median())

# -------------------------------
# Step 5: Convert Target
# -------------------------------

df["target"] = (df["target"] > 0).astype(int)

# -------------------------------
# Step 6: Save CSV
# -------------------------------
df=df.drop_duplicates()
df.to_csv("heart.csv", index=False)

# -------------------------------
# Step 7: Verification
# -------------------------------

print("=" * 50)
print("Shape")
print(df.shape)

print("=" * 50)
print("First 10 Rows")
print(df.head(10))

print("=" * 50)
print("Last 10 Rows")
print(df.tail(10))

print("=" * 50)
print("Data Types")
print(df.dtypes)

print("=" * 50)
print("Missing Values")
print(df.isnull().sum())

print("=" * 50)
print("Target Distribution")
print(df["target"].value_counts())

print("=" * 50)
print("heart.csv created successfully!")