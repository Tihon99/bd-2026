import pandas as pd
from pathlib import Path
import sys
root=Path(sys.argv[1])
c=pd.read_csv(root/'Competitions.csv',usecols=['TotalTeams','TotalCompetitors','RewardType','RewardQuantity','HostSegmentTitle'])
c=c[c.HostSegmentTitle.isin(['Featured','Playground','Getting Started','Research'])]
print(c.shape,c[['TotalTeams','TotalCompetitors']].describe())
cash=c[c.RewardType.eq('USD')&c.RewardQuantity.gt(0)]
print('USD',len(cash),cash.RewardQuantity.median())
u=pd.read_csv(root/'Users.csv',usecols=['PerformanceTier'])
print(u.PerformanceTier.value_counts(dropna=False))
t=pd.read_parquet(root.parent/'processed/teams_dataset.parquet')
for name in ['max_prev_comps','n_subs_first7d']:
 print(t.groupby(pd.cut(t[name],[-1,0,4,float('inf')]),observed=True).top10.agg(['size','sum','mean']))

