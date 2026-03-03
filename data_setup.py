import pandas as pd
import numpy as np
import sqlite3
import xgboost as xgb
import pickle

# 1. Create a dummy customer dataset
np.random.seed(42)
n_customers = 1000

data = {
    'customer_id': range(1, n_customers + 1),
    'name': [f"Customer_{i}" for i in range(1, n_customers + 1)],
    'age': np.random.randint(18, 70, n_customers),
    'tenure_months': np.random.randint(1, 60, n_customers),
    'balance': np.random.uniform(100, 10000, n_customers).round(2),
    'support_calls': np.random.randint(0, 10, n_customers),
}

df = pd.DataFrame(data)

# Simulate Churn based on some logic
df['churn_prob'] = (df['support_calls'] * 0.1) + (1 / (df['tenure_months'] + 1)) - (df['balance'] * 0.00001)
df['churn_prob'] = 1 / (1 + np.exp(-df['churn_prob'])) # Sigmoid to [0,1]
df['churn'] = (df['churn_prob'] > 0.55).astype(int)
df.drop('churn_prob', axis=1, inplace=True)

# 2. Save to SQLite Database
conn = sqlite3.connect('telecom.db')
df.to_sql('customers', conn, index=False, if_exists='replace')
conn.close()

# 3. Train an XGBoost Model
X = df[['age', 'tenure_months', 'balance', 'support_calls']]
y = df['churn']

model = xgb.XGBClassifier(eval_metric='logloss')
model.fit(X, y)

# Save the model
with open('xgboost_retention_model.pkl', 'wb') as f:
    pickle.dump(model, f)

print("Setup complete: Created 'telecom.db' and 'xgboost_retention_model.pkl'.")
