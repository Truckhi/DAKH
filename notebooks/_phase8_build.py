"""Build and execute the Phase 8 research notebook from audited Phase 7 code."""

from pathlib import Path
import json
import nbformat as nbf
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "notebooks/07_ablation_study.ipynb"
TARGET = ROOT / "notebooks/08_interpretation_robustness.ipynb"
old = nbf.read(SOURCE, as_version=4)
cells = []


def section(number, title, purpose, method, result="Kết quả được tính và hiển thị ở ô mã ngay dưới."):
    cells.append(nbf.v4.new_markdown_cell(
        f"## 8.{number}. {title}\n\n**Mục đích và lý do:** {purpose}\n\n"
        f"**Phương pháp:** {method}\n\n**Kết quả và ý nghĩa:** {result}"))


def code(source):
    cells.append(nbf.v4.new_code_cell(source))


def old_code(i):
    code(old.cells[i].source)


cells.append(nbf.v4.new_markdown_cell(
    "# Phase 8 — Model Interpretation & Robustness Analysis\n\n"
    "FLoRA, 275 sinh viên; target `proposal_score` (0–15). E0 và E5 là trọng tâm; E7 là kiểm tra phụ. "
    "Các so sánh là khám phá trên dữ liệu quan sát, không phải suy luận nhân quả hay xác nhận ngoài mẫu độc lập. "
    "Chạy từ thư mục gốc dự án hoặc `notebooks/`."))

section(1, "Research Objectives", "Kiểm tra đặc trưng mô hình dùng và độ vững của cải thiện MAE rất nhỏ.",
        "Tái lập trước; sau đó dùng permutation trên outer test, hệ số Ridge, so sánh ghép cặp theo sinh viên và bootstrap cụm sinh viên.")

section(2, "Load and Validate Phase 7 Outputs", "Đảm bảo dependency và schema thực tế đúng trước mọi diễn giải.",
        "Đọc các CSV Phase 4–7; kiểm tra ID, target, missing, inf, nhóm feature, khóa OOF và PASS Phase 7.")
code('''from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, Markdown
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.inspection import permutation_importance

ROOT = Path.cwd().resolve()
if not (ROOT / "outputs/features_baseline.csv").is_file(): ROOT = ROOT.parent
OUT = ROOT / "outputs"
files = ["features_baseline.csv","features_improved.csv","features_controls.csv",
 "feature_dictionary.csv","cv_fold_assignments.csv","baseline_oof_predictions.csv",
 "baseline_model_results.csv","phase6_oof_predictions.csv","phase6_model_results.csv",
 "phase7_feature_group_audit.csv","phase7_feature_membership_audit.csv",
 "phase7_ablation_results.csv","phase7_oof_predictions.csv","phase7_fold_level_results.csv",
 "phase7_best_params.csv","phase7_paired_comparison.csv",
 "phase7_reproduction_check.csv","phase7_error_analysis.csv",
 "phase7_sequence_sensitivity.csv"]
assert all((OUT/f).is_file() for f in files), [f for f in files if not (OUT/f).is_file()]
tables = {f[:-4]:pd.read_csv(OUT/f, dtype={"user_id":"string"}) for f in files}
display(pd.DataFrame([{"file":f,"rows":len(tables[f[:-4]]),
 "columns":list(tables[f[:-4]].columns)} for f in files]))
base, full, controls = (tables[k] for k in ["features_baseline","features_improved","features_controls"])
dictionary, assignments = (tables[k] for k in ["feature_dictionary","cv_fold_assignments"])
phase7_oof = tables["phase7_oof_predictions"]
phase7_folds = tables["phase7_fold_level_results"]
phase7_params = tables["phase7_best_params"]
prior_check = tables["phase7_reproduction_check"]
assert set(prior_check.experiment_id)=={"E0","E7"} and prior_check.status.eq("PASS").all(), "Dependency failure: Phase 7 E0/E7 reproduction"
for label,frame in [("base",base),("improved",full),("controls",controls)]:
 assert len(frame)==275 and frame.user_id.is_unique and frame.user_id.notna().all(), label
assert set(base.user_id)==set(full.user_id)==set(controls.user_id)
full=full.set_index("user_id").loc[base.user_id].reset_index()
assert np.array_equal(base.proposal_score.to_numpy(),full.proposal_score.to_numpy())
assert base.proposal_score.between(0,15).all() and base.proposal_score.notna().all()
B=[c for c in base if c not in ("user_id","proposal_score")]
improved_predictors=[c for c in full if c not in ("user_id","proposal_score")]
assert len(B)==48 and len(improved_predictors)==128 and base[B].equals(full[B])
for label,frame,cols in [("base",base,B),("improved",full,improved_predictors)]:
 assert not frame[cols].select_dtypes(exclude=np.number).columns.tolist(), label
 assert not np.isinf(frame[cols].to_numpy(float)).any(), label
 print(label,"missing predictor cells",int(frame[cols].isna().sum().sum()))
assert dictionary.feature_name.is_unique
assert set(dictionary.feature_name)==set(improved_predictors)|(set(controls)-{"user_id"})
assert len(assignments)==1375 and not assignments.duplicated(["user_id","repeat"]).any()
assert not phase7_oof.duplicated(["experiment_id","model","user_id","repeat","fold"]).any()
assert np.isfinite(phase7_oof[["y_true","y_pred","absolute_error"]].to_numpy(float)).all()
print("Phase 7 reproduction dependency: PASS; unique students:",base.user_id.nunique())''')

section(3, "Select Models for Interpretation", "E0 là đối chứng, E5 có MAE nhỏ nhất đã quan sát ở Phase 7, E7 kiểm tra Sequence.",
        "Giữ đúng thành viên nhóm B/P/S/A và thứ tự cột từ Phase 7; E5 là lựa chọn khám phá có selection bias.")
code('''metadata=dictionary.set_index("feature_name")
P_groups={"process","process_ratio","process_log","activity_time"}
P=[c for c in improved_predictors if metadata.loc[c,"feature_group"] in P_groups]
S=[c for c in improved_predictors if metadata.loc[c,"feature_group"]=="sequence"]
A=[c for c in improved_predictors if metadata.loc[c,"feature_group"]=="annotation"]
assert len(B)==48 and len(P)==39 and len(S)==39 and len(A)==2
group_map={c:g for g,cols in [("B",B),("P",P),("S",S),("A",A)] for c in cols}
assert set(group_map)==set(improved_predictors)
experiments={"E0":("B",),"E5":("B","P","A"),"E7":("B","P","S","A")}
audit=tables["phase7_feature_group_audit"].set_index("experiment_id")
membership=tables["phase7_feature_membership_audit"].set_index("feature_name")
raw_features={e:[c for c in improved_predictors if group_map[c] in gs] for e,gs in experiments.items()}
for e,cols in raw_features.items():
 assert cols==json.loads(audit.loc[e,"raw_feature_names"])
 assert set(cols)==set(membership.index[membership[e]])
display(pd.DataFrame([{"experiment":e,"raw_features":len(cols),"groups":"+".join(experiments[e])} for e,cols in raw_features.items()]))''')

section(4, "Reconstruct Fixed Cross Validation", "Không tạo outer split mới.",
        "Dùng 25 cặp repeat/fold từ bảng phân công đã lưu; mỗi sinh viên là test đúng một lần trong mỗi repeat.")
code('''user_ids=base.user_id.copy(); y=base.proposal_score.copy()
assert sorted(assignments.repeat.unique())==[1,2,3,4,5]
assert all(sorted(g.fold.unique())==[1,2,3,4,5] for _,g in assignments.groupby("repeat"))
assert assignments.groupby("repeat").user_id.nunique().eq(275).all()
assert assignments.groupby(["repeat","fold"]).size().between(54,56).all()
outer_splits=[]
for repeat in range(1,6):
 for fold in range(1,6):
  ids=set(assignments.loc[(assignments.repeat==repeat)&(assignments.fold==fold),"user_id"])
  test_idx=np.flatnonzero(user_ids.isin(ids).to_numpy())
  train_idx=np.flatnonzero(~user_ids.isin(ids).to_numpy())
  assert len(test_idx)+len(train_idx)==275 and set(user_ids.iloc[test_idx])==ids
  outer_splits.append((repeat,fold,train_idx,test_idx))
assert len(outer_splits)==25
display(assignments.groupby(["repeat","fold"]).size().unstack())''')

section(5, "Refit Ridge Models on Outer Folds", "Cần mô hình fitted theo từng train fold để giải thích trên test fold.",
        "Lặp lại audit target-free của Phase 7, median imputation, variance filter, standard scaling, inner KFold(5, shuffle=True, random_state=42), cùng alpha grid.")
code('''def audit_behavioral(frame,columns):
 x=frame[columns].copy()
 constant=[c for c in x if x[c].nunique(dropna=False)<=1]
 duplicate={}; kept=[]
 for col in x:
  if col in constant: continue
  match=next((earlier for earlier in kept if x[col].equals(x[earlier])),None)
  if match is None: kept.append(col)
  else: duplicate[col]=match
 return x[kept],constant,duplicate

model_inputs={}
for e,cols in raw_features.items():
 X,constant,duplicate=audit_behavioral(full,cols)
 assert list(X)==json.loads(audit.loc[e,"final_feature_names"])
 assert len(constant)==audit.loc[e,"n_constant_features"] and len(duplicate)==audit.loc[e,"n_duplicate_features"]
 model_inputs[e]=X
inner_cv=KFold(n_splits=5,shuffle=True,random_state=42)
alpha_grid={"model__alpha":[0.01,0.1,1,10,100,1000]}
def ridge_pipeline():
 return Pipeline([("imputer",SimpleImputer(strategy="median")),("variance",VarianceThreshold()),
                  ("scaler",StandardScaler()),("model",Ridge())])
fits={}; reproduced=[]; fit_params=[]
for e,X in model_inputs.items():
 for repeat,fold,train_idx,test_idx in outer_splits:
  search=GridSearchCV(ridge_pipeline(),alpha_grid,scoring="neg_mean_absolute_error",
                      cv=inner_cv,refit=True,n_jobs=1,error_score="raise")
  search.fit(X.iloc[train_idx],y.iloc[train_idx])
  estimator=search.best_estimator_
  pred=estimator.predict(X.iloc[test_idx])
  assert np.isfinite(pred).all()
  fits[e,repeat,fold]=(estimator,test_idx)
  reproduced.append(pd.DataFrame({"experiment_id":e,"model":"Ridge","user_id":user_ids.iloc[test_idx].to_numpy(),
                   "repeat":repeat,"fold":fold,"y_true":y.iloc[test_idx].to_numpy(),"y_pred":pred}))
  fit_params.append({"experiment_id":e,"model":"Ridge","repeat":repeat,"fold":fold,
                     "best_params":json.dumps(search.best_params_,sort_keys=True),"inner_cv_MAE":-search.best_score_})
 print(e,"fitted 25 folds",flush=True)
reproduced=pd.concat(reproduced,ignore_index=True)
fit_params=pd.DataFrame(fit_params)
assert len(fits)==75 and len(reproduced)==4125
print("Fitted Ridge models:",len(fits))''')

section(6, "Phase 7 Reproduction Check", "Interpretation chỉ hợp lệ nếu predictions khớp Phase 7.",
        "Ghép đúng student/repeat/fold, kiểm tra target, best alpha, inner score, prediction và MAE. Sai lệch làm dừng notebook.")
code('''reproduction_rows=[]
for e in experiments:
 old=phase7_oof.loc[(phase7_oof.experiment_id==e)&(phase7_oof.model=="Ridge")]
 new=reproduced.loc[reproduced.experiment_id==e]
 joined=new.merge(old,on=["experiment_id","model","user_id","repeat","fold"],
                  how="outer",suffixes=("_phase8","_phase7"),indicator=True,validate="one_to_one")
 members=len(joined)==1375 and joined._merge.eq("both").all()
 target_ok=members and np.array_equal(joined.y_true_phase8.to_numpy(),joined.y_true_phase7.to_numpy())
 pred_diff=float(np.max(np.abs(joined.y_pred_phase8-joined.y_pred_phase7))) if members else np.inf
 params=fit_params.loc[fit_params.experiment_id==e].merge(
  phase7_params.loc[phase7_params.experiment_id==e],on=["experiment_id","model","repeat","fold"],
  how="outer",suffixes=("_phase8","_phase7"),indicator=True,validate="one_to_one")
 params_ok=(len(params)==25 and params._merge.eq("both").all()
  and params.best_params_phase8.eq(params.best_params_phase7).all()
  and np.allclose(params.inner_cv_MAE_phase8,params.inner_cv_MAE_phase7,rtol=0,atol=1e-8))
 old_mae=phase7_folds.loc[(phase7_folds.experiment_id==e)&(phase7_folds.model=="Ridge"),"MAE"].mean()
 new_mae=joined.assign(abs_err=(joined.y_pred_phase8-joined.y_true_phase8).abs()).abs_err.mean()
 mae_diff=float(new_mae-old_mae)
 passed=members and target_ok and params_ok and pred_diff<=1e-8 and abs(mae_diff)<=1e-8
 reproduction_rows.append({"experiment_id":e,"n_oof":len(joined),"membership_pass":members,
  "target_pass":target_ok,"best_params_pass":params_ok,"max_abs_prediction_difference":pred_diff,
  "delta_MAE":mae_diff,"status":"PASS" if passed else "FAIL"})
reproduction=pd.DataFrame(reproduction_rows)
reproduction.to_csv(OUT/"phase8_reproduction_check.csv",index=False)
display(reproduction)
assert reproduction.status.eq("PASS").all(), "STOP: Phase 8 reproduction failed; no importance/robustness conclusions"''')

section(7, "Permutation Feature Importance", "Đo mức tăng MAE khi phá một cột trên outer test.",
        "sklearn permutation_importance, scoring negative MAE, 10 shuffles có seed cố định. Giá trị dương nghĩa MAE tăng; các folds lặp chồng lấn.")
code('''permutation_rows=[]
for e,X in model_inputs.items():
 for repeat,fold,_,_ in outer_splits:
  estimator,test_idx=fits[e,repeat,fold]
  result=permutation_importance(estimator,X.iloc[test_idx],y.iloc[test_idx],
   scoring="neg_mean_absolute_error",n_repeats=10,random_state=8000+1000*int(e[1:])+10*repeat+fold,n_jobs=1)
  # sklearn returns baseline negative MAE minus permuted negative MAE = MAE_after - MAE_before.
  for j,name in enumerate(X.columns):
   for p,value in enumerate(result.importances[j]):
    permutation_rows.append({"experiment_id":e,"feature_name":name,"feature_group":group_map[name],
     "repeat":repeat,"fold":fold,"permutation_repeat":p+1,"importance_MAE":float(value)})
 print(e,"permutation complete",flush=True)
permutation=pd.DataFrame(permutation_rows)
assert len(permutation)==sum(X.shape[1]*25*10 for X in model_inputs.values())
perm_fold=permutation.groupby(["experiment_id","feature_name","feature_group","repeat","fold"],as_index=False).importance_MAE.mean()
perm_summary=perm_fold.groupby(["experiment_id","feature_name","feature_group"],as_index=False).agg(
 mean_importance_MAE=("importance_MAE","mean"),median_importance_MAE=("importance_MAE","median"),
 std_fold_importance_MAE=("importance_MAE","std"),positive_folds=("importance_MAE",lambda z:int((z>0).sum())),
 negative_folds=("importance_MAE",lambda z:int((z<0).sum())),n_folds=("importance_MAE","size"))
display(perm_summary.query("experiment_id=='E5'").nlargest(15,"mean_importance_MAE"))''')

section(8, "Ridge Coefficient Analysis", "Kiểm tra dấu và độ lớn hệ số qua folds.",
        "Map hệ số sau imputer và variance filter về cột gốc; hệ số thuộc thang StandardScaler. Hệ số không là tác động nhân quả.")
code('''coefficient_rows=[]
for (e,repeat,fold),(estimator,test_idx) in fits.items():
 names=np.array(model_inputs[e].columns)
 kept=estimator.named_steps["variance"].get_support()
 coef=estimator.named_steps["model"].coef_
 assert len(coef)==int(kept.sum())
 mapped=dict(zip(names[kept],coef))
 for name in names:
  coefficient_rows.append({"experiment_id":e,"feature_name":name,"feature_group":group_map[name],
   "repeat":repeat,"fold":fold,"retained_in_fold":bool(name in mapped),
   "coefficient_standardized":float(mapped[name]) if name in mapped else 0.0,
   "alpha":float(estimator.named_steps["model"].alpha)})
coefficients=pd.DataFrame(coefficient_rows)
def sign_consistency(v):
 nonzero=v[np.abs(v)>1e-12]
 return float(max((nonzero>0).mean(),(nonzero<0).mean())) if len(nonzero) else 0.0
coefficient_stability=coefficients.groupby(["experiment_id","feature_name","feature_group"],as_index=False).agg(
 mean_coefficient=("coefficient_standardized","mean"),median_coefficient=("coefficient_standardized","median"),
 mean_absolute_coefficient=("coefficient_standardized",lambda z:float(np.abs(z).mean())),
 std_coefficient=("coefficient_standardized","std"),
 positive_folds=("coefficient_standardized",lambda z:int((z>1e-12).sum())),
 negative_folds=("coefficient_standardized",lambda z:int((z< -1e-12).sum())),
 zero_folds=("coefficient_standardized",lambda z:int((np.abs(z)<=1e-12).sum())),
 sign_consistency=("coefficient_standardized",sign_consistency),
 retained_folds=("retained_in_fold","sum"))
display(coefficient_stability.query("experiment_id=='E5'").nlargest(12,"mean_absolute_coefficient"))''')

section(9, "Grouped Permutation Importance", "Đo thông tin của cả nhóm có tương quan nội bộ.",
        "Hoán vị cùng row index cho mọi cột của một nhóm trên outer test, 10 lần có seed cố định. Phá quan hệ giữa nhóm và nhóm khác có thể tạo tổ hợp phi thực tế.")
code('''group_rows=[]
for e,X in model_inputs.items():
 for repeat,fold,_,_ in outer_splits:
  estimator,test_idx=fits[e,repeat,fold]
  test=X.iloc[test_idx].copy()
  truth=y.iloc[test_idx]
  before=mean_absolute_error(truth,estimator.predict(test))
  rng=np.random.default_rng(9000+1000*int(e[1:])+10*repeat+fold)
  for group in experiments[e]:
   cols=[c for c in X if group_map[c]==group]
   for p in range(1,11):
    perm=rng.permutation(len(test))
    changed=test.copy()
    changed.loc[:,cols]=test.iloc[perm][cols].to_numpy()
    after=mean_absolute_error(truth,estimator.predict(changed))
    group_rows.append({"experiment_id":e,"feature_group":group,"repeat":repeat,"fold":fold,
     "permutation_repeat":p,"baseline_MAE":before,"permuted_MAE":after,"importance_MAE":after-before})
 print(e,"grouped permutation complete",flush=True)
group_importance=pd.DataFrame(group_rows)
group_fold=group_importance.groupby(["experiment_id","feature_group","repeat","fold"],as_index=False).importance_MAE.mean()
group_summary=group_fold.groupby(["experiment_id","feature_group"],as_index=False).agg(
 mean_importance_MAE=("importance_MAE","mean"),median_importance_MAE=("importance_MAE","median"),
 std_fold_importance_MAE=("importance_MAE","std"),positive_folds=("importance_MAE",lambda z:int((z>0).sum())),
 negative_folds=("importance_MAE",lambda z:int((z<0).sum())))
display(group_summary)''')

section(10, "Fold-level Robustness", "Xem chênh lệch MAE có lặp lại qua 25 test folds không.",
        "Ghép các fold cùng repeat/fold; báo mean, median, spread, wins và theo repeat. Không dùng t-test vì folds không độc lập.")
code('''fold_source=phase7_folds.loc[(phase7_folds.model=="Ridge")&(phase7_folds.experiment_id.isin(experiments))]
dummy_oof=tables["phase6_oof_predictions"].loc[
 (tables["phase6_oof_predictions"].experiment=="Baseline")&
 (tables["phase6_oof_predictions"].model=="Dummy")].copy()
assert len(dummy_oof)==1375
assert not dummy_oof.duplicated(["user_id","repeat","fold"]).any()
assert dummy_oof[["user_id","repeat","fold"]].sort_values(["user_id","repeat","fold"]).reset_index(drop=True).equals(
 assignments.sort_values(["user_id","repeat","fold"]).reset_index(drop=True))
dummy_folds=dummy_oof.groupby(["repeat","fold"],as_index=False).absolute_error.mean().rename(columns={"absolute_error":"MAE"})
fold_wide=fold_source.pivot(index=["repeat","fold"],columns="experiment_id",values="MAE").reset_index()
fold_wide=fold_wide.merge(dummy_folds.rename(columns={"MAE":"Dummy"}),on=["repeat","fold"],validate="one_to_one")
fold_pairs=[("E5","E0"),("E7","E0"),("E5","E7"),("E5","Dummy")]
fold_rows=[]
for candidate,reference in fold_pairs:
 for r in fold_wide.itertuples(index=False):
  d=getattr(r,candidate)-getattr(r,reference)
  fold_rows.append({"candidate":candidate,"reference":reference,"repeat":r.repeat,"fold":r.fold,
   "MAE_candidate":getattr(r,candidate),"MAE_reference":getattr(r,reference),"delta_MAE":d})
fold_robustness=pd.DataFrame(fold_rows)
fold_summary=fold_robustness.groupby(["candidate","reference"],as_index=False).agg(
 mean_delta=("delta_MAE","mean"),median_delta=("delta_MAE","median"),std_delta=("delta_MAE","std"),
 min_delta=("delta_MAE","min"),max_delta=("delta_MAE","max"),
 wins=("delta_MAE",lambda z:int((z< -1e-12).sum())),
 losses=("delta_MAE",lambda z:int((z>1e-12).sum())),
 ties=("delta_MAE",lambda z:int((np.abs(z)<=1e-12).sum())))
display(fold_summary)
display(fold_robustness.groupby(["candidate","reference","repeat"]).delta_MAE.mean().unstack())''')

section(11, "Student-level Robustness", "Mỗi sinh viên có 5 repeated OOF errors; đơn vị độc lập mô tả là sinh viên.",
        "Lấy mean của 5 absolute errors rồi ghép E0/E5/E7/Dummy theo user_id; không lấy absolute error của mean prediction.")
code('''dummy_for_student=dummy_oof.assign(experiment_id="E0")
all_oof=pd.concat([phase7_oof.loc[(phase7_oof.model=="Ridge")&
 phase7_oof.experiment_id.isin(experiments)],dummy_for_student],ignore_index=True)
all_oof["label"]=np.where(all_oof.model.eq("Dummy"),"Dummy",all_oof.experiment_id)
assert not all_oof.duplicated(["label","user_id","repeat"]).any()
assert all_oof.groupby(["label","user_id"]).size().eq(5).all()
assert all_oof.groupby("user_id").y_true.nunique().eq(1).all()
errors=all_oof.groupby(["user_id","label"],as_index=False).agg(
 mean_absolute_error=("absolute_error","mean"),mean_prediction=("y_pred","mean"),
 y_true=("y_true","first"),n_repeats=("repeat","nunique"))
wide=errors.pivot(index="user_id",columns="label",values="mean_absolute_error")
wide.columns=["MAE_"+c for c in wide.columns]
student_errors=wide.reset_index().merge(base[["user_id","proposal_score"]],on="user_id",validate="one_to_one")
for candidate,reference in [("E5","E0"),("E5","Dummy"),("E5","E7")]:
 student_errors[f"delta_{candidate}_vs_{reference}"]=student_errors[f"MAE_{candidate}"]-student_errors[f"MAE_{reference}"]
assert len(student_errors)==275 and student_errors.user_id.is_unique
for col in [c for c in student_errors if c.startswith("delta_")]:
 z=student_errors[col]
 print(col,"mean",z.mean(),"median",z.median(),"better",(z< -1e-12).sum(),
       "worse",(z>1e-12).sum(),"tie",(np.abs(z)<=1e-12).sum())
display(student_errors.head())''')

section(12, "Influential Student Sensitivity", "Kiểm tra chênh lệch nhỏ có phụ thuộc một sinh viên không.",
        "Lần lượt bỏ contribution của một sinh viên khỏi mean paired OOF MAE, không refit; đây là metric sensitivity, không là LOOCV.")
code('''influential_rows=[]
for candidate,reference in [("E5","E0"),("E5","Dummy"),("E5","E7")]:
 col=f"delta_{candidate}_vs_{reference}"
 z=student_errors[col].to_numpy(); original=z.mean()
 for uid,value in zip(student_errors.user_id,z):
  after=(z.sum()-value)/(len(z)-1)
  influential_rows.append({"candidate":candidate,"reference":reference,"user_id":uid,
   "student_delta_MAE":value,"original_delta_MAE":original,"delta_after_removal":after,
   "sign_reversal":bool(np.sign(after)!=np.sign(original))})
influential=pd.DataFrame(influential_rows)
influential_summary=influential.groupby(["candidate","reference"],as_index=False).agg(
 original_delta=("original_delta_MAE","first"),min_after_removal=("delta_after_removal","min"),
 max_after_removal=("delta_after_removal","max"),sign_reversals=("sign_reversal","sum"))
display(influential_summary)''')

section(13, "Error Analysis by Score Group", "Xem lỗi theo vùng điểm thấp, giữa, cao và thiên lệch dự đoán.",
        "Dùng đúng ngưỡng tertile Phase 7 từ y thật. Dùng mean của 5 absolute OOF errors; nhóm target chỉ phục vụ phân tích mô tả.")
code('''q1,q2=np.quantile(y,[1/3,2/3])
assert q1<q2
student_errors["score_group"]=pd.cut(student_errors.proposal_score,[-np.inf,q1,q2,np.inf],
 labels=["Low","Middle","High"],include_lowest=True).astype(str)
phase7_groups=tables["phase7_error_analysis"].set_index("score_group")
assert student_errors.groupby("score_group").size().to_dict()==phase7_groups.n_students.to_dict()
signed=all_oof.assign(signed_error=lambda x:x.y_pred-x.y_true).groupby(["user_id","label"],as_index=False).signed_error.mean()
signed_wide=signed.pivot(index="user_id",columns="label",values="signed_error").add_prefix("signed_").reset_index()
student_group=student_errors.merge(signed_wide,on="user_id",validate="one_to_one")
score_rows=[]
for group,g in student_group.groupby("score_group"):
 for label in ["E0","E5","E7","Dummy"]:
  score_rows.append({"score_group":group,"model":label,"n_students":len(g),
   "mean_true_score":g.proposal_score.mean(),"mean_student_OOF_MAE":g[f"MAE_{label}"].mean(),
   "mean_signed_error":g[f"signed_{label}"].mean(),
   "delta_MAE_vs_E0":g[f"MAE_{label}"].mean()-g.MAE_E0.mean(),
   "lower_tertile_cut":q1,"upper_tertile_cut":q2})
score_group_error=pd.DataFrame(score_rows)
display(score_group_error.sort_values(["score_group","model"]))''')

section(14, "Bootstrap Uncertainty", "Định lượng độ bất định của các chênh lệch MAE nhỏ.",
        "2000 resamples có hoàn lại ở cấp 275 sinh viên, giữ cả 5 OOF errors mỗi người. Percentile interval và tỷ lệ delta < 0 chỉ có điều kiện trên fitted CV/model selection.")
code('''rng=np.random.default_rng(202608)
bootstrap_rows=[]
for candidate,reference in [("E5","E0"),("E5","Dummy"),("E5","E7")]:
 z=student_errors[f"delta_{candidate}_vs_{reference}"].to_numpy()
 draws=np.empty(2000)
 for i in range(2000): draws[i]=z[rng.integers(0,len(z),len(z))].mean()
 lo,hi=np.quantile(draws,[0.025,0.975])
 bootstrap_rows.append({"candidate":candidate,"reference":reference,"observed_delta_MAE":z.mean(),
  "ci_2_5":lo,"ci_97_5":hi,"proportion_delta_below_zero":(draws<0).mean(),
  "n_students":len(z),"n_bootstrap":len(draws),"seed":202608})
 if reference=="Dummy": bootstrap_dummy=draws.copy()
bootstrap_uncertainty=pd.DataFrame(bootstrap_rows)
display(bootstrap_uncertainty)
print("Conditional student resampling only; not a full generalization CI, not a selection-bias correction, not a significance test.")''')

section(15, "SHAP (Optional)", "SHAP không thiết yếu với Ridge khi permutation và coefficients đã có.",
        "Bỏ qua để giữ trọng tâm, tránh thêm dependency và giải thích sai preprocessing.",
        "Optional analysis SKIPPED; không ảnh hưởng các kiểm tra bắt buộc.")
code('''shap_status="SKIPPED: permutation and coefficients provide the planned Ridge interpretation; no extra dependency installed"
print(shap_status)''')

section(16, "Visualization", "Cho thấy importance, dấu hệ số và độ lớn cải thiện trên đúng thang điểm.",
        "Tạo 7 PNG từ output thực tế; hiển thị trong notebook. Đường zero luôn có ở biểu đồ delta.")
code('''plt.rcParams.update({"figure.dpi":100,"savefig.dpi":150})
figure_paths=[]
def save_show(fig,slug):
 path=OUT/f"phase8_figure_{slug}.png"
 fig.tight_layout(); fig.savefig(path,bbox_inches="tight"); figure_paths.append(path)
 display(fig); plt.close(fig)

top=perm_summary.query("experiment_id=='E5'").nlargest(15,"mean_importance_MAE").iloc[::-1]
fig,ax=plt.subplots(figsize=(10,7)); ax.barh(top.feature_name,top.mean_importance_MAE,color="#39789b")
ax.axvline(0,color="black",lw=.8); ax.set(xlabel="Mean test MAE increase after permutation (score points)",title="E5: top 15 individual features")
save_show(fig,"01_top_features")

names=top.tail(10).feature_name.tolist()
co=coefficients.loc[(coefficients.experiment_id=="E5")&(coefficients.feature_name.isin(names))]
fig,ax=plt.subplots(figsize=(10,6))
ax.boxplot([co.loc[co.feature_name==n,"coefficient_standardized"] for n in names],vert=False,labels=names)
ax.axvline(0,color="black",lw=.8); ax.set(xlabel="Ridge coefficient per standardized predictor (score points)",title="E5: coefficient stability across 25 folds")
save_show(fig,"02_coefficients")

gs=group_summary.copy(); gs["label"]=gs.experiment_id+" / "+gs.feature_group
fig,ax=plt.subplots(figsize=(9,5)); ax.barh(gs.label,gs.mean_importance_MAE,color="#658d72")
ax.axvline(0,color="black",lw=.8); ax.set(xlabel="Mean test MAE increase after grouped permutation (score points)",title="Grouped permutation importance")
save_show(fig,"03_groups")

fig,ax=plt.subplots(figsize=(8,5)); ax.hist(student_errors.delta_E5_vs_E0,bins=30,color="#537ba0",alpha=.8)
ax.axvline(0,color="black",lw=.8); ax.axvline(student_errors.delta_E5_vs_E0.mean(),color="#a14343",label="Mean")
ax.set(xlabel="Student mean OOF MAE: E5 − E0 (score points)",ylabel="Students",title="Paired student errors; negative favors E5")
ax.legend(); save_show(fig,"04_student_delta")

fig,ax=plt.subplots(figsize=(8,5)); ax.hist(bootstrap_dummy,bins=35,color="#537ba0",alpha=.8)
ax.axvline(0,color="black",lw=.8); ax.axvline(bootstrap_uncertainty.query("reference=='Dummy'").observed_delta_MAE.iloc[0],color="#a14343",label="Observed")
ax.set(xlabel="Bootstrap E5 − Dummy mean OOF MAE (score points)",ylabel="Resamples",title="Conditional student bootstrap")
ax.legend(); save_show(fig,"05_bootstrap_dummy")

pivot=score_group_error.pivot(index="score_group",columns="model",values="mean_student_OOF_MAE").loc[["Low","Middle","High"],["E0","E5","E7","Dummy"]]
fig,ax=plt.subplots(figsize=(9,5)); pivot.plot.bar(ax=ax,rot=0)
ax.set(xlabel="Observed score tertile",ylabel="Mean student OOF MAE (score points)",title="Error by observed score group")
save_show(fig,"06_score_groups")

fig,ax=plt.subplots(figsize=(9,5))
data=[fold_robustness.loc[(fold_robustness.candidate==a)&(fold_robustness.reference==b),"delta_MAE"] for a,b in fold_pairs]
ax.boxplot(data,labels=[a+" − "+b for a,b in fold_pairs]); ax.axhline(0,color="black",lw=.8)
ax.set(ylabel="Paired fold MAE difference (score points)",title="Fold differences; folds overlap across repeats")
save_show(fig,"07_fold_deltas")
print("Figures saved:",len(figure_paths))''')

section(17, "Research Interpretation", "Trả lời câu hỏi RQ3 bằng số liệu đã tính, kể cả kết quả bất ổn.",
        "Tổng hợp trực tiếp bảng importance, nhóm, coefficients, student comparisons, uncertainty và score groups; không suy luận nhân quả.")
code('''top10=perm_summary.query("experiment_id=='E5'").nlargest(10,"mean_importance_MAE")
print("Top 10 E5 permutation importance:")
display(top10[["feature_name","feature_group","mean_importance_MAE","std_fold_importance_MAE","positive_folds","negative_folds"]])
print("E5 top-10 features with positive importance in >=20/25 folds:",int((top10.positive_folds>=20).sum()))
st=coefficient_stability.query("experiment_id=='E5' and feature_name in @names")
print("Highlighted E5 coefficients with same nonzero sign in >=20/25 folds:",int(((st.positive_folds>=20)|(st.negative_folds>=20)).sum()),"of",len(st))
display(group_summary)
display(fold_summary)
display(influential_summary)
display(bootstrap_uncertainty)
display(score_group_error)
print("Interpretation: E5 was selected after comparing 8 configurations on the same data. ")
print("The tiny MAE differences and negative mean R2 in Phase 7 limit evidence for RQ3; grouped importance is model reliance, not a causal effect.")''')

section(18, "Limitations", "Đặt các phát hiện vào đúng phạm vi nghiên cứu.",
        "Đối chiếu thiết kế dữ liệu, CV, model selection, feature correlation và bản chất retrospective/observational.",
        "275 sinh viên, 128 raw features, tương quan giữa predictors, sequence sparse, annotation không đều, telemetry là proxy, chỉ một loại nhiệm vụ; full-task behavior chỉ hỗ trợ dự đoán hồi cứu. Không có external validation. Repeated folds không độc lập; student bootstrap trên OOF errors chỉ là độ bất định có điều kiện và không sửa selection bias của E5. Permutation và coefficients không chứng minh nhân quả. R² âm và lợi thế rất nhỏ trước Dummy hạn chế giá trị dự đoán.")

section(19, "Save and Validate Outputs", "Đảm bảo các CSV/PNG nghiên cứu tái sử dụng được.",
        "Chỉ ghi prefix phase8_; đọc lại từng CSV, kiểm tra khóa duy nhất, số dòng, numeric finite và ảnh PNG không rỗng.")
code('''summary_rows=[]
for r in fold_summary.itertuples(index=False):
 summary_rows.append({"finding":"fold_delta","comparison":r.candidate+" vs "+r.reference,
  "value":r.mean_delta,"detail":f"wins={r.wins}; losses={r.losses}; ties={r.ties}","status":"DESCRIPTIVE"})
for r in bootstrap_uncertainty.itertuples(index=False):
 summary_rows.append({"finding":"student_bootstrap","comparison":r.candidate+" vs "+r.reference,
  "value":r.observed_delta_MAE,"detail":f"95% percentile [{r.ci_2_5:.6f}, {r.ci_97_5:.6f}]; P(delta<0)={r.proportion_delta_below_zero:.3f}","status":"CONDITIONAL"})
for r in group_summary.itertuples(index=False):
 summary_rows.append({"finding":"group_importance","comparison":r.experiment_id+" / "+r.feature_group,
  "value":r.mean_importance_MAE,"detail":f"positive folds={r.positive_folds}/25","status":"DESCRIPTIVE"})
summary_rows.append({"finding":"SHAP","comparison":"optional","value":0.0,"detail":shap_status,"status":"SKIPPED"})
summary=pd.DataFrame(summary_rows)
frames={
 "phase8_reproduction_check.csv":reproduction,
 "phase8_permutation_importance.csv":permutation,
 "phase8_permutation_summary.csv":perm_summary,
 "phase8_ridge_coefficients.csv":coefficients,
 "phase8_coefficient_stability.csv":coefficient_stability,
 "phase8_group_importance.csv":group_importance,
 "phase8_fold_robustness.csv":fold_robustness,
 "phase8_student_errors.csv":student_errors,
 "phase8_influential_student_analysis.csv":influential,
 "phase8_score_group_error.csv":score_group_error,
 "phase8_bootstrap_uncertainty.csv":bootstrap_uncertainty,
 "phase8_summary.csv":summary}
keys={
 "phase8_reproduction_check.csv":["experiment_id"],
 "phase8_permutation_importance.csv":["experiment_id","feature_name","repeat","fold","permutation_repeat"],
 "phase8_permutation_summary.csv":["experiment_id","feature_name"],
 "phase8_ridge_coefficients.csv":["experiment_id","feature_name","repeat","fold"],
 "phase8_coefficient_stability.csv":["experiment_id","feature_name"],
 "phase8_group_importance.csv":["experiment_id","feature_group","repeat","fold","permutation_repeat"],
 "phase8_fold_robustness.csv":["candidate","reference","repeat","fold"],
 "phase8_student_errors.csv":["user_id"],
 "phase8_influential_student_analysis.csv":["candidate","reference","user_id"],
 "phase8_score_group_error.csv":["score_group","model"],
 "phase8_bootstrap_uncertainty.csv":["candidate","reference"],
 "phase8_summary.csv":["finding","comparison"]}
for name,frame in frames.items():
 assert not frame.empty and not frame.duplicated(keys[name]).any(),name
 assert frame[keys[name]].notna().all().all(),name
 numeric=frame.select_dtypes(include=np.number)
 assert np.isfinite(numeric.to_numpy(float)).all(),name
 frame.to_csv(OUT/name,index=False)
 saved=pd.read_csv(OUT/name)
 assert len(saved)==len(frame) and not saved.duplicated(keys[name]).any(),name
 assert np.isfinite(saved.select_dtypes(include=np.number).to_numpy(float)).all(),name
for p in figure_paths: assert p.is_file() and p.stat().st_size>1000
config={"outer_source":"outputs/cv_fold_assignments.csv","outer_folds":25,"inner_cv":"KFold(5, shuffle=True, random_state=42)",
 "alpha_grid":alpha_grid,"permutation_repeats":10,"bootstrap_iterations":2000,"bootstrap_seed":202608,
 "group_permutation_seed_formula":"9000 + 1000*experiment_number + 10*repeat + fold",
 "phase7_dependency":"PASS","shap":shap_status}
(OUT/"phase8_analysis_config.json").write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding="utf-8")
print("Validated CSV:",len(frames),"PNG:",len(figure_paths),"JSON: 1")''')

section(20, "Phase 8 Final Summary", "Đưa kết luận ngắn gọn có thể dùng trong báo cáo.",
        "In trạng thái tái lập, top features, group importance, so sánh sinh viên, bootstrap và các giới hạn cần nêu.")
code('''assert reproduction.status.eq("PASS").all() and len(figure_paths)>=6 and len(frames)==12
print("Phase 8 completed successfully")
print("Reproduction:",dict(zip(reproduction.experiment_id,reproduction.status)))
print("Top E5 features:",", ".join(top10.feature_name))
print("E5 vs E0 student wins/losses/ties:",int((student_errors.delta_E5_vs_E0< -1e-12).sum()),
 int((student_errors.delta_E5_vs_E0>1e-12).sum()),int((np.abs(student_errors.delta_E5_vs_E0)<=1e-12).sum()))
print("Bootstrap intervals:")
display(bootstrap_uncertainty[["candidate","reference","observed_delta_MAE","ci_2_5","ci_97_5","proportion_delta_below_zero"]])
print("Next: independent cohort validation; pre-specified feature sets and prospective early-prediction design.")''')

nb=nbf.v4.new_notebook(cells=cells,metadata={"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},
 "language_info":{"name":"python"}})
nbf.validate(nb)
TARGET.write_text(nbf.writes(nb),encoding="utf-8")
print("Notebook created:",TARGET,"code cells:",sum(c.cell_type=="code" for c in nb.cells),flush=True)
client=NotebookClient(nb,timeout=3600,kernel_name="python3",resources={"metadata":{"path":str(ROOT)}})
try:
    client.execute()
finally:
    TARGET.write_text(nbf.writes(nb),encoding="utf-8")
print("Notebook executed and saved:",TARGET,flush=True)
