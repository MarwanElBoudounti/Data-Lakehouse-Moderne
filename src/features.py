import pandas as pd
import numpy as np

def prepare_features(df, target='actual_price'):
    df = df.copy()
    # Ensure date features exist
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        df['order_month'] = df['date'].dt.month
        df['day_of_week'] = df['date'].dt.dayofweek + 1

    # Fill missing numeric values
    for col in ['margin', 'discount', 'quantity']:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

    # Categorical encoding - use one-hot for region and category
    cats = []
    for c in ['region', 'category']:
        if c in df.columns:
            cats.append(c)

    df = pd.get_dummies(df, columns=cats, dummy_na=False)

    feature_cols = []
    for c in ['quantity', 'order_month', 'day_of_week', 'margin', 'discount']:
        if c in df.columns:
            feature_cols.append(c)

    # add all one-hot columns
    ohe_cols = [c for c in df.columns if any(prefix + '_' in c for prefix in ['region', 'category'])]
    feature_cols.extend(ohe_cols)

    X = df[feature_cols].fillna(0)
    y = df[target] if target in df.columns else None
    return X, y, feature_cols
