# %% [markdown]
# # Optional ML Extension — Baseline model for "high demand"
# **Zeth Tang · CS133 · Fall 2026**
#
# **Question:** using only what a developer decides *before launch* (category, monetization, price, content rating,
# size), how well can we predict whether an app reaches **100K+ installs**?
#
# **Leakage rules.** Excluded on purpose: `Rating Count` and `Rating` (ratings only exist *after* people install,
# so rating count is almost a copy of installs), `Maximum/Minimum Installs` (the target itself), and
# `Editors Choice` (awarded to apps that are already popular). Release year is also excluded: older apps have
# simply had more time to collect installs, which is not something a developer chooses.

# %%
import pandas as pd, numpy as np
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, balanced_accuracy_score, classification_report, accuracy_score
SEED = 42

clean = pd.read_parquet('../data/processed/google_play_clean.parquet')
df = clean.sample(600_000, random_state=SEED)          # sample for speed; the full data gives the same picture
df['y'] = (df['Minimum Installs'] >= 100_000).astype(int)
cat_cols = ['Category', 'monetization', 'Content Rating']
num_cols = ['Price', 'size_mb']
X, y = df[cat_cols + num_cols], df['y']
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, stratify=y, random_state=SEED)
print(f"Train {len(X_tr):,} / test {len(X_te):,}; positive rate (100K+) = {y.mean():.1%}")

# %%
pre = ColumnTransformer([
    ('cat', OneHotEncoder(handle_unknown='ignore', min_frequency=50), cat_cols),
    ('num', make_pipeline(SimpleImputer(strategy='median'), StandardScaler()), num_cols),
])
model = make_pipeline(pre, LogisticRegression(max_iter=2000, class_weight='balanced'))
model.fit(X_tr, y_tr)
proba = model.predict_proba(X_te)[:, 1]
pred = (proba >= 0.5).astype(int)

majority = np.zeros_like(y_te)
metrics = pd.DataFrame({
    'Majority-class baseline (always "not 100K+")': [accuracy_score(y_te, majority), balanced_accuracy_score(y_te, majority), 0.5],
    'Logistic regression': [accuracy_score(y_te, pred), balanced_accuracy_score(y_te, pred), roc_auc_score(y_te, proba)],
}, index=['accuracy', 'balanced accuracy', 'ROC AUC']).T
metrics.round(3)

# %%
print(classification_report(y_te, pred, target_names=['< 100K', '100K+'], digits=3))

# %% [markdown]
# ### Which features push the prediction up or down? (largest coefficients)

# %%
names = model[0].get_feature_names_out()
coef = pd.Series(model[-1].coef_[0], index=names).sort_values()
pd.concat([coef.head(8), coef.tail(8)]).round(3).to_frame('log-odds coefficient')

# %% [markdown]
# ### Subgroup check: does the model work equally well in every category?

# %%
te = X_te.assign(y=y_te.values, p=proba)
sub = (te.groupby('Category')
         .apply(lambda g: pd.Series({'test_apps': len(g), 'positive_rate': g.y.mean(),
                                     'AUC': roc_auc_score(g.y, g.p) if g.y.nunique() == 2 else np.nan}))
         .sort_values('AUC'))
print(f"Category AUC range: {sub.AUC.min():.2f} – {sub.AUC.max():.2f} (overall {roc_auc_score(y_te, proba):.2f})")
pd.concat([sub.head(5), sub.tail(5)]).round(3)

# %%
metrics.to_csv('../data/processed/ml_metrics.csv')
sub.to_csv('../data/processed/ml_auc_by_category.csv')

# %% [markdown]
# ## Interpretation
# - **Accuracy is the wrong yardstick here.** Only 8% of apps reach 100K+, so a "model" that always says *no* scores
#   92% accuracy while finding zero successful apps. We therefore report balanced accuracy and ROC AUC.
# - The logistic regression reaches **ROC AUC ≈ 0.75** and **balanced accuracy ≈ 0.68**, clearly better than the
#   baseline (0.50). It catches ~65% of the apps that reach 100K+, but only ~17% of its "100K+" predictions are correct.
# - The strongest signals match the statistics: **Free + Ads + IAP** pushes the prediction up most; **Paid** and
#   plain **Free** push it down; game genres (Simulation, Role Playing, Racing) push it up; Events, Food & Drink and
#   Business push it down.
# - **Subgroup check:** performance is uneven. AUC ranges from ≈ 0.52 (Personalization, close to a coin flip) to
#   ≈ 0.81 (Auto & Vehicles). In some categories the pre-launch choices tell us almost nothing.
# - **Takeaway:** the choices a developer makes before launch explain part of demand, but most of it depends on things
#   the dataset does not contain (quality, marketing budget, brand, timing). The model is a description of patterns,
#   not a tool for deciding how to launch an app, and it inherits the survivorship bias of the snapshot.
