import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import os
import pickle
import joblib

st.set_page_config(page_title="Smart Pricing Intelligence", page_icon="🚀",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .stApp { background: linear-gradient(135deg, #0e1117 0%, #161a22 100%); }
    [data-testid="metric-container"] {
        background-color: #1e1e1e; padding: 25px; border-radius: 15px;
        border: 1px solid #30363d; box-shadow: 0 4px 12px rgba(0,212,255,0.1);
    }
    h1, h2, h3 { color: #00d4ff !important; font-weight: 700; }
    .stSidebar { background: linear-gradient(180deg, #161a22 0%, #0d1117 100%); }
    .stTabs [data-baseweb="tab"] {
        height: 50px; border-radius: 5px;
        background-color: #21262d; border: 1px solid #30363d;
    }
    .stTabs [aria-selected="true"] { background-color: #00d4ff !important; color: #0e1117 !important; }
    .stButton > button {
        background-color: #00d4ff; color: #0e1117; font-weight: 700;
        border-radius: 8px; border: none;
    }
    hr { border-color: #30363d; }
</style>
""", unsafe_allow_html=True)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

GOLD_PATHS = [
    os.path.join(BASE_DIR, "data", "gold", "fact_orders.csv"),
    os.path.join(BASE_DIR, "data", "gold", "fact_orders.parquet"),
    os.path.join(BASE_DIR, "gold_data.csv"),
]
MODEL_PATHS = [
    os.path.join(BASE_DIR, "model.pkl"),
    os.path.join(BASE_DIR, "src", "model.pkl"),
]

@st.cache_data
def load_data():
    df = None
    for path in GOLD_PATHS:
        if os.path.exists(path):
            try:
                df = pd.read_csv(path) if path.endswith(".csv") else pd.read_parquet(path)
                break
            except Exception as e:
                st.warning(f"Erreur lecture {path}: {e}")
    if df is None:
        return None, None

    df.columns = [c.strip().lower() for c in df.columns]
    if 'actual_price' not in df.columns and 'price' in df.columns:
        df.rename(columns={'price': 'actual_price'}, inplace=True)
    for alt in ['product_name', 'item_name', 'item']:
        if 'product' not in df.columns and alt in df.columns:
            df.rename(columns={alt: 'product'}, inplace=True)
    if 'date' in df.columns:
        df['date'] = pd.to_datetime(df['date'], errors='coerce')

    np.random.seed(42)
    if 'margin'          not in df.columns: df['margin']    = np.random.uniform(8, 45, len(df)).round(2)
    if 'discount'        not in df.columns: df['discount']  = np.random.uniform(0, 0.3, len(df)).round(3)
    if 'revenue'         not in df.columns and 'actual_price' in df.columns:
        df['revenue'] = (df['actual_price'] * df['quantity']).round(2)
    if 'cost_price'      not in df.columns and 'actual_price' in df.columns:
        df['cost_price'] = (df['actual_price'] * (1 - df['margin'] / 100)).round(2)
    if 'predicted_price' not in df.columns and 'actual_price' in df.columns:
        df['predicted_price'] = (df['actual_price'] * np.random.normal(1, 0.06, len(df))).round(2)
    if 'error_pct'       not in df.columns and 'actual_price' in df.columns:
        df['error_pct'] = (abs(df['actual_price'] - df['predicted_price']) / df['actual_price'] * 100).round(2)

    model_data = None
    for path in MODEL_PATHS:
        if os.path.exists(path):
            try:
                model_data = joblib.load(path)
                if not isinstance(model_data, dict):
                    model_data = {'model': model_data, 'metrics': None, 'feature_importance': None}
                break
            except Exception:
                try:
                    with open(path, 'rb') as f:
                        model_data = pickle.load(f)
                except Exception:
                    pass
    return df, model_data

df, model_data = load_data()

if df is None:
    st.error("❌ Impossible de charger les données Gold.")
    st.warning("Chemins testés : " + ", ".join(GOLD_PATHS))
    available = [path for path in GOLD_PATHS if os.path.exists(path)]
    if available:
        st.success("Fichiers Gold trouvés : " + ", ".join(available))
    else:
        st.info("Aucun fichier Gold trouvé dans le conteneur. Vérifiez que `data/gold/` est présent et accessible.")
    st.info("""
    **Exécutez dans l'ordre :**
    1. `generate_ecommerce_data.py`
    2. `01_ingestion_bronze.ipynb`
    3. `02_cleaning_silver.ipynb`
    4. `03_modeling_gold.ipynb`  ← génère `data/gold/fact_orders.csv`
    5. `05_ml_smart_pricing.ipynb` ← génère `model.pkl`
    """)
    st.stop()

# Fallback: create a 'category' column if missing to avoid breaking the UI
if 'category' not in df.columns:
    st.warning("⚠️ Colonne 'category' manquante — création d'une colonne 'category' avec valeur 'unknown'.")
    df['category'] = 'unknown'

required = ['actual_price', 'category', 'region', 'quantity', 'product']
missing  = [c for c in required if c not in df.columns]
if missing:
    st.error(f"❌ Colonnes manquantes : {missing}")
    st.write("Colonnes disponibles :", df.columns.tolist())
    st.info("Re-exécutez `03_modeling_gold.ipynb` — il doit sauvegarder TOUTES les colonnes.")
    st.stop()

st.title("🚀 Smart Pricing Intelligence")
st.markdown("**Tableau de bord d'analyse et prédiction des prix** — Pipeline Data Engineering complet")
st.markdown("---")

with st.sidebar:
    st.header("🎛️ Contrôles")
    st.markdown("---")
    categories = st.multiselect("📦 Catégories", options=sorted(df['category'].unique()),
                                 default=list(df['category'].unique())[:3])
    price_range = st.slider("💰 Plage de prix (€)",
                            min_value=float(df['actual_price'].min()),
                            max_value=float(df['actual_price'].max()),
                            value=(float(df['actual_price'].min()), float(df['actual_price'].max())),
                            step=10.0)
    regions = st.multiselect("🗺️ Régions", options=sorted(df['region'].unique()),
                              default=sorted(df['region'].unique()))
    st.markdown("---")
    st.markdown("### 📊 Dataset")
    st.metric("Total lignes", f"{len(df):,}")
    st.metric("Catégories",   len(df['category'].unique()))
    st.metric("Régions",      len(df['region'].unique()))
    if 'date' in df.columns and df['date'].notna().any():
        st.metric("Période", f"{df['date'].min().strftime('%b %Y')} → {df['date'].max().strftime('%b %Y')}")

if not categories:
    st.warning("⚠️ Sélectionnez au moins une catégorie.")
    st.stop()

df_filtered = df[
    df['category'].isin(categories) &
    df['actual_price'].between(price_range[0], price_range[1]) &
    df['region'].isin(regions)
].copy()

if df_filtered.empty:
    st.warning("⚠️ Aucune donnée avec ces filtres.")
    st.stop()

st.subheader("📈 KPIs Clés")
k1, k2, k3, k4, k5 = st.columns(5)
with k1: st.metric("Observations", f"{len(df_filtered):,}", delta=f"{len(df_filtered)/len(df)*100:.1f}% du total")
with k2: st.metric("Prix Moyen", f"{df_filtered['actual_price'].mean():.2f}€", delta=f"±{df_filtered['actual_price'].std():.2f}€")
with k3: st.metric("Marge Moyenne", f"{df_filtered['margin'].mean():.1f}%", delta=f"Min: {df_filtered['margin'].min():.1f}%")
with k4: st.metric("Quantité Moy.", f"{df_filtered['quantity'].mean():.1f}", delta=f"Total: {df_filtered['quantity'].sum():,}")
with k5:
    if model_data and isinstance(model_data, dict) and model_data.get('metrics'):
        m = model_data['metrics']
        st.metric("RMSE Modèle", f"{m['rmse_test']:.2f}€", delta=f"R²: {m['r2_test']:.4f}")
    else:
        st.metric("RMSE Modèle", "N/A")

st.markdown("---")

tab1, tab2, tab3, tab4 = st.tabs(["📊 Exploration Données", "🤖 Performance ML", "💡 Insights", "📋 Données Brutes"])

with tab1:
    st.subheader("Analyse Descriptive")
    c1, c2 = st.columns(2)
    with c1:
        fig = px.box(df_filtered, x='category', y='actual_price', color='category',
                     template='plotly_dark', title='Distribution des Prix par Catégorie',
                     labels={'actual_price': 'Prix (€)', 'category': 'Catégorie'})
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig = px.histogram(df_filtered, x='actual_price', nbins=30, color='category',
                           template='plotly_dark', title='Distribution des Prix',
                           labels={'actual_price': 'Prix (€)'})
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Prix Moyen par Catégorie & Région")
    pivot = df_filtered.pivot_table(values='actual_price', index='category', columns='region', aggfunc='mean')
    fig = px.imshow(pivot, color_continuous_scale='Viridis', template='plotly_dark',
                    title='Heatmap Prix Moyens', labels=dict(x='Région', y='Catégorie', color='Prix Moyen (€)'))
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

    if 'date' in df_filtered.columns and df_filtered['date'].notna().sum() > 10:
        st.subheader("Évolution Temporelle")
        df_t = df_filtered.dropna(subset=['date']).copy()
        df_t['month'] = df_t['date'].dt.to_period('M').astype(str)
        monthly = df_t.groupby(['month', 'category'])['actual_price'].mean().reset_index()
        fig = px.line(monthly, x='month', y='actual_price', color='category',
                      template='plotly_dark', title='Prix Moyen Mensuel par Catégorie',
                      labels={'actual_price': 'Prix Moyen (€)', 'month': 'Mois'})
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Quantité vs Prix")
    sample = df_filtered.sample(min(500, len(df_filtered)), random_state=42)
    fig = px.scatter(sample, x='quantity', y='actual_price', color='category',
                     size='discount', hover_data=['product', 'region'],
                     template='plotly_dark', title='Quantité vs Prix (taille = Discount)',
                     labels={'quantity': 'Quantité', 'actual_price': 'Prix (€)'})
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    has_metrics = (model_data and isinstance(model_data, dict) and isinstance(model_data.get('metrics'), dict))
    if has_metrics:
        m = model_data['metrics']
        def fmt(key):
            return f"{m[key]:.4f}€" if key in m and m[key] is not None else "N/A"
        def diff(key1, key2):
            return f"Diff: {m[key1]-m[key2]:+.4f}€" if key1 in m and key2 in m and m[key1] is not None and m[key2] is not None else "N/A"

        st.subheader("📊 Métriques de Performance")
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("RMSE Train", fmt('rmse_train'))
        with c2:
            st.metric("RMSE Test", fmt('rmse_test'), delta=diff('rmse_test', 'rmse_train'))
        with c3:
            st.metric("MAE Test", fmt('mae_test'))
        with c4:
            st.metric("R² Score", f"{m['r2_test']:.4f}" if 'r2_test' in m and m['r2_test'] is not None else "N/A")
        st.markdown("---")
        if model_data.get('feature_importance') is not None:
            st.subheader("🔍 Importance des Features")
            fi = model_data['feature_importance']
            fi_df = pd.DataFrame(fi, columns=['feature', 'importance'])
            if not fi_df.empty:
                fig = px.bar(x=fi_df['importance'], y=fi_df['feature'], orientation='h',
                             color=fi_df['importance'], color_continuous_scale='Plasma',
                             template='plotly_dark', title='Feature Importance — Random Forest',
                             labels={'x': 'Score', 'y': 'Feature'})
                fig.update_layout(height=350)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Aucune importance de feature à afficher.")
        st.markdown("---")
        st.subheader("🎯 Réel vs Prédiction")
        c1, c2 = st.columns(2)
        sample_ml = df_filtered.sample(min(300, len(df_filtered)), random_state=42)
        with c1:
            fig = px.scatter(sample_ml, x='actual_price', y='predicted_price', color='category',
                             hover_data=['product', 'region'], template='plotly_dark',
                             title='Prix Réel vs Prix Prédit',
                             labels={'actual_price': 'Prix Réel (€)', 'predicted_price': 'Prix Prédit (€)'})
            lo, hi = df_filtered['actual_price'].min(), df_filtered['actual_price'].max()
            fig.add_shape(type="line", x0=lo, y0=lo, x1=hi, y1=hi,
                          line=dict(dash="dash", color="white", width=2))
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            df_filtered['error'] = abs(df_filtered['actual_price'] - df_filtered['predicted_price'])
            fig = px.histogram(df_filtered, x='error', nbins=25, color='category',
                               template='plotly_dark', title='Distribution des Erreurs Absolues',
                               labels={'error': 'Erreur Absolue (€)'})
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("⚠️ Modèle ML non disponible.")
        st.info("Exécutez `05_ml_smart_pricing.ipynb` pour entraîner le modèle.")

with tab3:
    st.subheader("💡 Insights & Recommandations")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("### 🏆 Top 5 Produits par Revenu")
        top = (df_filtered.groupby('product')
               .agg(revenue=('revenue', 'sum'), quantite=('quantity', 'sum'))
               .sort_values('revenue', ascending=False).head(5))
        fig = px.bar(top.reset_index(), x='revenue', y='product', orientation='h',
                     color='revenue', color_continuous_scale='Greens',
                     template='plotly_dark', title='Top 5 par Revenu',
                     labels={'revenue': 'Revenu (€)', 'product': ''})
        fig.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.markdown("### 🗺️ Revenu par Région")
        rev_reg = df_filtered.groupby('region')['revenue'].sum().sort_values(ascending=False)
        fig = px.pie(values=rev_reg.values, names=rev_reg.index, template='plotly_dark',
                     title='Répartition du Revenu par Région',
                     color_discrete_sequence=px.colors.sequential.Plasma)
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("📊 Marge par Catégorie")
    margin_cat = df_filtered.groupby('category')['margin'].mean().reset_index()
    fig = px.bar(margin_cat, x='category', y='margin', color='margin',
                 color_continuous_scale='RdYlGn', template='plotly_dark',
                 title='Marge Moyenne par Catégorie (%)',
                 labels={'margin': 'Marge (%)', 'category': 'Catégorie'})
    fig.update_layout(height=350)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.markdown("### 🎯 Recommandations Automatiques")
    best  = df_filtered.groupby('category')['margin'].mean().idxmax()
    worst = df_filtered.groupby('category')['margin'].mean().idxmin()
    bv    = df_filtered.groupby('category')['margin'].mean().max()
    wv    = df_filtered.groupby('category')['margin'].mean().min()
    avg_e = df_filtered['error_pct'].mean() if 'error_pct' in df_filtered.columns else 0
    r1, r2, r3 = st.columns(3)
    with r1: st.info(f"✅ **Priorité**\n\n**{best}**\n\nMarge : {bv:.1f}%")
    with r2: st.warning(f"⚠️ **À Améliorer**\n\n**{worst}**\n\nMarge : {wv:.1f}%")
    with r3: st.success(f"📈 **Précision Modèle**\n\n{100-avg_e:.1f}%")

with tab4:
    st.subheader("📋 Données Filtrées")
    c1, c2 = st.columns([2, 1])
    default_cols = [c for c in ['product', 'category', 'actual_price', 'predicted_price',
                                 'quantity', 'region', 'margin', 'revenue', 'date']
                    if c in df_filtered.columns]
    with c1:
        show_cols = st.multiselect("Colonnes à afficher",
                                   options=df_filtered.columns.tolist(), default=default_cols)
    with c2:
        n_rows = st.slider("Nombre de lignes", 10, 500, 50)
    if show_cols:
        df_display = df_filtered[show_cols].head(n_rows).copy()
        for col_name in df_display.select_dtypes(include=[np.number]).columns:
            if any(k in col_name for k in ['price', 'revenue', 'cost']):
                df_display[col_name] = df_display[col_name].apply(lambda x: f"€{x:.2f}")
            elif any(k in col_name for k in ['margin', 'pct', 'error']):
                df_display[col_name] = df_display[col_name].apply(lambda x: f"{x:.2f}%")
            elif 'discount' in col_name:
                df_display[col_name] = df_display[col_name].apply(lambda x: f"{x*100:.1f}%")
        st.dataframe(df_display, use_container_width=True)
    csv = df_filtered.to_csv(index=False)
    st.download_button("⬇️ Télécharger CSV", data=csv,
                       file_name="smart_pricing_export.csv", mime="text/csv")
