"""
Quick test script to validate the bridge dataset
"""
import pandas as pd

# Load the dataset
df = pd.read_csv('data/raw/tn_highways_bridges.csv')

print("=" * 60)
print("TAMIL NADU BRIDGES & FLYOVERS DATASET")
print("=" * 60)
print(f"\nTotal records: {len(df)}")
print(f"Bridges (BR): {len(df[df['Bridge_ID'].str.startswith('BR')])}")
print(f"Flyovers (FO): {len(df[df['Bridge_ID'].str.startswith('FO')])}")

print("\n" + "=" * 60)
print("SAMPLE BRIDGE NAMES")
print("=" * 60)
for i, row in df.head(10).iterrows():
    print(f"{row['Bridge_ID']}: {row['Road_Name']}")

print("\n" + "=" * 60)
print("CONDITION SUMMARY")
print("=" * 60)
print(f"Average Condition Index: {df['Current_Condition_Index'].mean():.1f}")
print(f"Best Condition: {df['Current_Condition_Index'].max():.1f}")
print(f"Worst Condition: {df['Current_Condition_Index'].min():.1f}")

print("\n" + "=" * 60)
print("CRITICAL BRIDGES (Condition < 65)")
print("=" * 60)
critical = df[df['Current_Condition_Index'] < 65].sort_values('Current_Condition_Index')
for i, row in critical.iterrows():
    print(f"{row['Bridge_ID']}: {row['Road_Name'][:40]:40} - Condition: {row['Current_Condition_Index']:.1f}")

print("\n" + "=" * 60)
print("DATASET READY FOR PREDICTIONS!")
print("=" * 60)
