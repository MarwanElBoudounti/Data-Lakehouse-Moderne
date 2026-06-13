import os
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score, mean_absolute_error
from src.features import prepare_features

BASE = os.path.dirname(os.path.abspath(__file__))
GOLD_CSV = os.path.join(BASE, 'data', 'gold', 'fact_orders.csv')
GOLD_PARQUET = os.path.join(BASE, 'data', 'gold', 'fact_orders.parquet')
MODEL_PATH = os.path.join(BASE, 'model.pkl')

def load_gold():
    if os.path.exists(GOLD_PARQUET):
        df = pd.read_parquet(GOLD_PARQUET)
    elif os.path.exists(GOLD_CSV):
        df = pd.read_csv(GOLD_CSV)
    else:
        raise FileNotFoundError('Gold fact_orders not found')
    return df

def train():
    print('📥 Loading Gold data...')
    df = load_gold()
    print(f'Rows: {len(df)}, Columns: {len(df.columns)}')

    X, y, feature_cols = prepare_features(df, target='actual_price')
    if y is None:
        raise ValueError('Target column actual_price missing')

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=2026)

    print('⚙️ Training RandomForestRegressor...')
    model = RandomForestRegressor(n_estimators=100, random_state=2026, n_jobs=-1)
    model.fit(X_train, y_train)

    preds_test = model.predict(X_test)
    preds_train = model.predict(X_train)

    # sklearn versions differ on mean_squared_error signature (squared arg)
    try:
        rmse_test = mean_squared_error(y_test, preds_test, squared=False)
        rmse_train = mean_squared_error(y_train, preds_train, squared=False)
    except TypeError:
        rmse_test = mean_squared_error(y_test, preds_test) ** 0.5
        rmse_train = mean_squared_error(y_train, preds_train) ** 0.5

    mae_test = mean_absolute_error(y_test, preds_test)
    r2 = r2_score(y_test, preds_test)

    # feature importances
    importances = model.feature_importances_
    fi = list(zip(feature_cols, importances))
    fi = sorted(fi, key=lambda x: x[1], reverse=True)

    model_data = {
        'model': model,
        'metrics': {
            'rmse_train': float(rmse_train),
            'rmse_test': float(rmse_test),
            'mae_test': float(mae_test),
            'r2_test': float(r2)
        },
        'feature_importance': fi
    }

    joblib.dump(model_data, MODEL_PATH)
    print(f'✅ Model saved to {MODEL_PATH}')
    print(f'📊 RMSE Train: {rmse_train:.4f}, RMSE Test: {rmse_test:.4f}, R2: {r2:.4f}')

if __name__ == '__main__':
    train()
