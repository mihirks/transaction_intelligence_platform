import lightgbm as lgb
import pandas as pd
import matplotlib.pyplot as plt

model = lgb.Booster(model_file="fraud_lgbm.txt")
feature_names = model.feature_name()
importances = model.feature_importance(importance_type="gain")

fi_df = pd.DataFrame({
    "feature": feature_names,
    "importance": importances
}).sort_values(by="importance", ascending=False)

print(fi_df)
fi_df.plot(kind="barh", x="feature", y="importance", legend=False)
plt.show()
