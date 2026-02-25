"""
Quick Demo of Interactive Prediction
"""

import subprocess
import time

print("="*70)
print("DEMO: Infrastructure Prediction System")
print("="*70)
print()
print("This script demonstrates the interactive prediction system.")
print()
print("To use the interactive prediction:")
print("1. Run: python interactive_predict.py")
print("2. Select infrastructure type (1 for Bridge, 2 for Road)")
print("3. Enter the infrastructure name (e.g., 'Napier', 'Palar', 'Kathipara')")
print("4. View the prediction results")
print()
print("Available bridges in the database:")
print("-" * 70)

import pandas as pd

# Load and display available bridges
try:
    df1 = pd.read_csv("data/raw/chennai_bridges.csv", on_bad_lines='skip')
    df2 = pd.read_csv("data/raw/tn_highways_bridges.csv", on_bad_lines='skip')
    
    print("\nChennai Bridges:")
    if 'Bridge_Name' in df1.columns:
        for name in df1['Bridge_Name'].dropna().unique()[:10]:
            print(f"  - {name}")
    
    print("\nTamil Nadu Highway Bridges (sample):")
    if 'Road_Name' in df2.columns:
        for name in df2['Road_Name'].dropna().unique()[:15]:
            # Extract bridge name from road name
            if '_' in str(name):
                bridge_name = str(name).split('_')[0]
                print(f"  - {bridge_name}")
    
    print(f"\nTotal bridges available: {len(df1) + len(df2)}")
    
except Exception as e:
    print(f"Error loading data: {e}")

print()
print("="*70)
print("To start the interactive prediction, run:")
print("  python interactive_predict.py")
print("="*70)
