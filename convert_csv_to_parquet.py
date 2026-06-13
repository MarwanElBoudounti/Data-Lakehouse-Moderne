import os
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))

FILES = [
    (os.path.join(BASE, 'data', 'silver', 'orders_clean.csv'), os.path.join(BASE, 'data', 'silver', 'orders_clean.parquet')),
    (os.path.join(BASE, 'data', 'silver', 'customers_clean.csv'), os.path.join(BASE, 'data', 'silver', 'customers_clean.parquet')),
    (os.path.join(BASE, 'data', 'gold', 'fact_orders.csv'), os.path.join(BASE, 'data', 'gold', 'fact_orders.parquet')),
    (os.path.join(BASE, 'data', 'gold', 'dim_customers.csv'), os.path.join(BASE, 'data', 'gold', 'dim_customers.parquet')),
]

def convert(src, dst):
    if not os.path.exists(src):
        print(f"⚠️ Source missing: {src}")
        return False
    print(f"Converting {src} → {dst} ...")
    df = pd.read_csv(src)
    # If a folder with the target name exists (e.g., dataset folder), write a file inside it
    if os.path.isdir(dst):
        dst_file = os.path.join(dst, 'part-0.parquet')
    else:
        dst_file = dst
    os.makedirs(os.path.dirname(dst_file), exist_ok=True)
    try:
        df.to_parquet(dst_file, index=False)
        print(f"✅ Wrote: {dst_file}")
        return True
    except Exception as e:
        print(f"❌ Failed to write parquet: {e}")
        return False

def main():
    for src, dst in FILES:
        convert(src, dst)

if __name__ == '__main__':
    main()
