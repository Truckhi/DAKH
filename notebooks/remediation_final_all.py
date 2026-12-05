"""Fold-safe E0-E7 validation; outputs only remediation_final_* files.

Run: py notebooks/remediation_final_all.py [--all]
Default reuses the already validated E0/E5/E7 folds from Phase 10 and fits
E1/E2/E3/E4/E6. --all refits every configuration (for isolated reproduction).
"""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, KFold
from remediation_fold_safe import ALPHAS, NUMERIC_TOL, pipeline

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'outputs'
GROUPS={
 'E0':('B',),'E1':('B','P'),'E2':('B','S'),'E3':('B','A'),
 'E4':('B','P','S'),'E5':('B','P','A'),'E6':('B','S','A'),'E7':('B','P','S','A')}

def main(refit_all=False):
 base=pd.read_csv(OUT/'features_baseline.csv',dtype={'user_id':'string'})
 full=pd.read_csv(OUT/'features_improved.csv',dtype={'user_id':'string'})
 dictionary=pd.read_csv(OUT/'feature_dictionary.csv')
 assignments=pd.read_csv(OUT/'cv_fold_assignments.csv',dtype={'user_id':'string'})
 old=pd.read_csv(OUT/'phase7_oof_predictions.csv',dtype={'user_id':'string'})
 old_params=pd.read_csv(OUT/'phase7_best_params.csv')
 old_audit=pd.read_csv(OUT/'phase7_feature_group_audit.csv')
 old_membership=pd.read_csv(OUT/'phase7_feature_membership_audit.csv')
 assert len(base)==len(full)==275 and base.user_id.is_unique and full.user_id.is_unique
 assert len(assignments)==1375 and not assignments.duplicated(['user_id','repeat']).any()
 full=full.set_index('user_id').loc[base.user_id].reset_index()
 assert np.array_equal(base.proposal_score.to_numpy(),full.proposal_score.to_numpy())
 y=base.proposal_score
 b=[c for c in base if c not in ('user_id','proposal_score')]
 names=[c for c in full if c not in ('user_id','proposal_score')]
 md=dictionary.set_index('feature_name').feature_group
 p=[c for c in names if md[c] in {'process','process_ratio','process_log','activity_time'}]
 s=[c for c in names if md[c]=='sequence']
 a=[c for c in names if md[c]=='annotation']
 assert (len(b),len(p),len(s),len(a))==(48,39,39,2)
 assert not set(b)&set(p) and not set(b)&set(s) and not set(b)&set(a)
 assert set(b+p+s+a)==set(names)
 assert base[b].equals(full[b])
 by_group={'B':b,'P':p,'S':s,'A':a}
 sets={eid:[c for c in names if c in set(sum((by_group[g] for g in groups),[]))]
       for eid,groups in GROUPS.items()}
 for eid,columns in sets.items():
  assert columns==json.loads(old_audit.set_index('experiment_id').loc[eid,'raw_feature_names'])
  expected=set(old_membership.loc[old_membership[eid].astype(str).str.lower()=='true','feature_name'])
  assert set(columns)==expected
 fit_ids=list(GROUPS) if refit_all else ['E1','E2','E3','E4','E6']
 folds=[]; preds=[]; filters=[]; params=[]
 inner=KFold(n_splits=5,shuffle=True,random_state=42)
 for eid in fit_ids:
  X=full[sets[eid]]
  for repeat in range(1,6):
   for fold in range(1,6):
    test_ids=set(assignments.loc[(assignments.repeat==repeat)&(assignments.fold==fold),'user_id'])
    test_idx=np.flatnonzero(base.user_id.isin(test_ids).to_numpy())
    train_idx=np.flatnonzero(~base.user_id.isin(test_ids).to_numpy())
    assert len(test_idx)==55 and len(train_idx)==220
    assert set(base.user_id.iloc[test_idx])==test_ids
    search=GridSearchCV(pipeline(),{'model__alpha':ALPHAS},scoring='neg_mean_absolute_error',
                        cv=inner,refit=True,n_jobs=1,error_score='raise')
    search.fit(X.iloc[train_idx],y.iloc[train_idx])
    fitted=search.best_estimator_; filt=fitted.named_steps['train_filter']
    assert filt.fit_rows_==220
    yt=y.iloc[test_idx].to_numpy(); yp=fitted.predict(X.iloc[test_idx])
    assert np.isfinite(yp).all()
    folds.append({'experiment_id':eid,'model':'Ridge','repeat':repeat,'fold':fold,
                  'MAE':mean_absolute_error(yt,yp),
                  'RMSE':np.sqrt(mean_squared_error(yt,yp)),'R2':r2_score(yt,yp)})
    preds.extend({'experiment_id':eid,'model':'Ridge','user_id':u,'repeat':repeat,'fold':fold,
                  'y_true':float(t),'y_pred':float(v),'absolute_error':float(abs(t-v)),
                  'squared_error':float((t-v)**2)}
                 for u,t,v in zip(base.user_id.iloc[test_idx],yt,yp))
    filters.append({'experiment_id':eid,'repeat':repeat,'fold':fold,'n_fit_rows':220,
                    'n_test_rows':55,'n_raw':len(sets[eid]),'n_constant':len(filt.constant_),
                    'n_duplicate':len(filt.duplicate_),'n_retained':len(filt.kept_),
                    'constant_names':json.dumps(filt.constant_),
                    'duplicate_mapping':json.dumps(filt.duplicate_),
                    'retained_names':json.dumps(filt.kept_)})
    params.append({'experiment_id':eid,'model':'Ridge','repeat':repeat,'fold':fold,
                   'best_params':json.dumps(search.best_params_,sort_keys=True),
                   'inner_cv_MAE':-search.best_score_})
  print(eid,'25 outer folds complete',flush=True)
 if not refit_all:
  prior_pred=pd.read_csv(OUT/'remediation_fold_safe_oof.csv',dtype={'user_id':'string'})
  prior_fold=pd.read_csv(OUT/'remediation_fold_safe_folds.csv')
  prior_filter=pd.read_csv(OUT/'remediation_fold_filter_log.csv')
  prior_params=pd.read_csv(OUT/'remediation_fold_safe_params.csv')
  reuse=['E0','E5','E7']
  preds.extend(prior_pred.loc[prior_pred.experiment_id.isin(reuse)].to_dict('records'))
  folds.extend(prior_fold.loc[prior_fold.experiment_id.isin(reuse)].to_dict('records'))
  filters.extend(prior_filter.loc[prior_filter.experiment_id.isin(reuse)].to_dict('records'))
  params.extend(prior_params.loc[prior_params.experiment_id.isin(reuse)].assign(model='Ridge').to_dict('records'))
 preds=pd.DataFrame(preds); folds=pd.DataFrame(folds); filters=pd.DataFrame(filters); params=pd.DataFrame(params)
 assert len(preds)==11000 and len(folds)==len(filters)==len(params)==200
 assert not preds.duplicated(['experiment_id','user_id','repeat','fold']).any()
 assert not params.duplicated(['experiment_id','repeat','fold']).any()
 keys=['experiment_id','user_id','repeat','fold']
 history=old.loc[old.model=='Ridge',keys+['y_true','y_pred']]
 joined=preds.merge(history,on=keys,how='outer',indicator=True,
                    suffixes=('_safe','_history'),validate='one_to_one')
 assert len(joined)==11000 and joined._merge.eq('both').all()
 assert np.array_equal(joined.y_true_safe.to_numpy(),joined.y_true_history.to_numpy())
 joined['abs_prediction_difference']=(joined.y_pred_safe-joined.y_pred_history).abs()
 oldp=old_params.loc[old_params.model=='Ridge',
                     ['experiment_id','repeat','fold','best_params']]
 param_join=params.merge(oldp,on=['experiment_id','repeat','fold'],how='outer',
                         suffixes=('_safe','_history'),indicator=True,validate='one_to_one')
 assert len(param_join)==200 and param_join._merge.eq('both').all()
 results=[]
 oldaudit=old_audit.set_index('experiment_id')
 for eid in GROUPS:
  v=joined.loc[joined.experiment_id==eid]
  f=folds.loc[folds.experiment_id==eid]
  h=old.loc[(old.experiment_id==eid)&(old.model=='Ridge')]
  hf=h.groupby(['repeat','fold']).absolute_error.mean()
  kept=filters.loc[filters.experiment_id==eid,'n_retained']
  ptest=param_join.loc[param_join.experiment_id==eid]
  hist_mae=float(hf.mean()); safe_mae=float(f.MAE.mean())
  maxdiff=float(v.abs_prediction_difference.max())
  changed=int((v.abs_prediction_difference>NUMERIC_TOL).sum())
  params_changed=int((ptest.best_params_safe!=ptest.best_params_history).sum())
  hist_n=int(oldaudit.loc[eid,'n_final_features'])
  status='PASS' if maxdiff<=NUMERIC_TOL and changed==0 and params_changed==0 and kept.eq(hist_n).all() and abs(hist_mae-safe_mae)<=NUMERIC_TOL else 'FAIL'
  results.append({'experiment_id':eid,'historical_mean_fold_MAE':hist_mae,
    'fold_safe_mean_fold_MAE':safe_mae,'MAE_difference':safe_mae-hist_mae,
    'fold_safe_mean_fold_RMSE':float(f.RMSE.mean()),
    'fold_safe_mean_fold_R2':float(f.R2.mean()),
    'max_abs_OOF_prediction_difference':maxdiff,'n_changed_predictions':changed,
    'n_raw_predictors':len(sets[eid]),'n_retained_predictors_min':int(kept.min()),
    'n_retained_predictors_max':int(kept.max()),
    'historical_n_retained_predictors':hist_n,
    'n_changed_best_params':params_changed,'n_oof':len(v),'status':status,
    'source':'refit' if eid in fit_ids else 'Phase 10 verified fold-safe artifacts'})
 comparison=pd.DataFrame(results)
 for name,frame in [('remediation_final_oof.csv',preds),
                    ('remediation_final_fold_metrics.csv',folds),
                    ('remediation_final_filter_log.csv',filters),
                    ('remediation_final_best_params.csv',params),
                    ('remediation_final_comparison.csv',comparison)]:
  frame.to_csv(OUT/name,index=False)
 print(comparison[['experiment_id','historical_mean_fold_MAE','fold_safe_mean_fold_MAE',
                   'max_abs_OOF_prediction_difference','n_changed_predictions',
                   'n_retained_predictors_min','status']].to_string(index=False),flush=True)
 return comparison

if __name__=='__main__': main('--all' in sys.argv[1:])
