"""Versioned fold-safe Ridge validation for E0, E5, E7 and Dummy.

Run from project root: py notebooks/remediation_fold_safe.py
Writes only outputs/remediation_* files. Historical artifacts are read-only.
"""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.dummy import DummyRegressor
from sklearn.feature_selection import VarianceThreshold
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GridSearchCV, KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
ALPHAS = [0.01, 0.1, 1, 10, 100, 1000]
NUMERIC_TOL = 1e-10
PRACTICAL_MAE_TOL = 0.01  # score units; descriptive threshold, not a significance test

class TrainOnlyFeatureFilter(BaseEstimator, TransformerMixin):
    """Drop constant and exact-duplicate columns using fit rows only."""
    def fit(self, X, y=None):
        if not isinstance(X, pd.DataFrame):
            raise TypeError("Expected DataFrame to retain feature names")
        self.columns_in_ = list(X.columns)
        self.fit_rows_ = len(X)
        self.constant_ = [c for c in X if X[c].nunique(dropna=False) <= 1]
        self.duplicate_ = {}
        kept = []
        for col in X:
            if col in self.constant_:
                continue
            earlier = next((k for k in kept if X[col].equals(X[k])), None)
            if earlier is None:
                kept.append(col)
            else:
                self.duplicate_[col] = earlier
        self.kept_ = kept
        if not kept:
            raise ValueError("No retained predictors")
        return self

    def transform(self, X):
        if not isinstance(X, pd.DataFrame) or not set(self.kept_).issubset(X):
            raise ValueError("Input lacks training-selected columns")
        return X.loc[:, self.kept_].copy()

def pipeline():
    return Pipeline([
        ("train_filter", TrainOnlyFeatureFilter()),
        ("imputer", SimpleImputer(strategy="median")),
        ("variance", VarianceThreshold()),
        ("scaler", StandardScaler()),
        ("model", Ridge()),
    ])

def main():
    base = pd.read_csv(OUT / "features_baseline.csv", dtype={"user_id": "string"})
    full = pd.read_csv(OUT / "features_improved.csv", dtype={"user_id": "string"})
    dictionary = pd.read_csv(OUT / "feature_dictionary.csv")
    assignments = pd.read_csv(OUT / "cv_fold_assignments.csv", dtype={"user_id": "string"})
    old = pd.read_csv(OUT / "phase7_oof_predictions.csv", dtype={"user_id": "string"})
    old_params = pd.read_csv(OUT / "phase7_best_params.csv")
    old_feature_counts = pd.read_csv(OUT / "phase7_feature_group_audit.csv")
    old_dummy = pd.read_csv(OUT / "phase6_oof_predictions.csv", dtype={"user_id": "string"})
    full = full.set_index("user_id").loc[base.user_id].reset_index()
    assert len(base) == 275 and base.user_id.is_unique and full.user_id.is_unique
    assert np.array_equal(base.proposal_score.to_numpy(), full.proposal_score.to_numpy())
    assert len(assignments) == 1375 and not assignments.duplicated(["user_id", "repeat"]).any()
    names = [c for c in full if c not in ("user_id", "proposal_score")]
    b = [c for c in base if c not in ("user_id", "proposal_score")]
    md = dictionary.set_index("feature_name").feature_group
    p = [c for c in names if md[c] in {"process", "process_ratio", "process_log", "activity_time"}]
    a = [c for c in names if md[c] == "annotation"]
    sets = {"E0": b, "E5": [c for c in names if c in set(b+p+a)], "E7": names}
    assert [len(sets[k]) for k in sets] == [48, 89, 128]
    assert base[b].equals(full[b])
    y = base.proposal_score
    fold_rows, pred_rows, filter_rows, param_rows = [], [], [], []
    inner_cv = KFold(n_splits=5, shuffle=True, random_state=42)
    for experiment, columns in sets.items():
        X = full[columns]
        for repeat in range(1, 6):
            for fold in range(1, 6):
                test_ids = set(assignments.loc[(assignments.repeat == repeat) & (assignments.fold == fold), "user_id"])
                test_idx = np.flatnonzero(base.user_id.isin(test_ids).to_numpy())
                train_idx = np.flatnonzero(~base.user_id.isin(test_ids).to_numpy())
                assert len(test_idx) == 55 and len(train_idx) == 220
                assert not set(base.user_id.iloc[train_idx]) & test_ids
                search = GridSearchCV(pipeline(), {"model__alpha": ALPHAS},
                    scoring="neg_mean_absolute_error", cv=inner_cv, refit=True,
                    n_jobs=1, error_score="raise")
                search.fit(X.iloc[train_idx], y.iloc[train_idx])
                model = search.best_estimator_
                filt = model.named_steps["train_filter"]
                assert filt.fit_rows_ == len(train_idx)
                assert set(filt.kept_).issubset(columns)
                yp = model.predict(X.iloc[test_idx])
                yt = y.iloc[test_idx].to_numpy()
                pred_rows.extend({"experiment_id":experiment,"model":"Ridge","repeat":repeat,"fold":fold,
                    "user_id":uid,"y_true":float(t),"y_pred":float(pred),"absolute_error":float(abs(t-pred)),
                    "squared_error":float((t-pred)**2)} for uid,t,pred in zip(base.user_id.iloc[test_idx],yt,yp))
                fold_rows.append({"experiment_id":experiment,"model":"Ridge","repeat":repeat,"fold":fold,
                    "MAE":mean_absolute_error(yt,yp),"RMSE":np.sqrt(mean_squared_error(yt,yp)),"R2":r2_score(yt,yp)})
                filter_rows.append({"experiment_id":experiment,"repeat":repeat,"fold":fold,
                    "n_fit_rows":filt.fit_rows_,"n_test_rows":len(test_idx),"n_raw":len(columns),
                    "n_constant":len(filt.constant_),"n_duplicate":len(filt.duplicate_),
                    "n_retained":len(filt.kept_),"n_after_variance":int(model.named_steps["variance"].get_support().sum()),
                    "constant_names":json.dumps(filt.constant_),"duplicate_mapping":json.dumps(filt.duplicate_),
                    "retained_names":json.dumps(filt.kept_)})
                param_rows.append({"experiment_id":experiment,"repeat":repeat,"fold":fold,
                    "best_params":json.dumps(search.best_params_,sort_keys=True),"inner_cv_MAE":-search.best_score_})
        print(f"{experiment}: 25 fold-safe outer folds", flush=True)
    # Dummy has no X-dependent filtering and is independently refit on the same outer train rows.
    for repeat in range(1, 6):
        for fold in range(1, 6):
            test_ids = set(assignments.loc[(assignments.repeat == repeat) & (assignments.fold == fold), "user_id"])
            test_idx = np.flatnonzero(base.user_id.isin(test_ids).to_numpy())
            train_idx = np.flatnonzero(~base.user_id.isin(test_ids).to_numpy())
            dummy = DummyRegressor(strategy="mean").fit(np.zeros((len(train_idx),1)),y.iloc[train_idx])
            yp = dummy.predict(np.zeros((len(test_idx),1)))
            yt = y.iloc[test_idx].to_numpy()
            pred_rows.extend({"experiment_id":"Dummy","model":"Dummy","repeat":repeat,"fold":fold,
                "user_id":uid,"y_true":float(t),"y_pred":float(pred),"absolute_error":float(abs(t-pred)),
                "squared_error":float((t-pred)**2)} for uid,t,pred in zip(base.user_id.iloc[test_idx],yt,yp))
            fold_rows.append({"experiment_id":"Dummy","model":"Dummy","repeat":repeat,"fold":fold,
                "MAE":mean_absolute_error(yt,yp),"RMSE":np.sqrt(mean_squared_error(yt,yp)),"R2":r2_score(yt,yp)})
    preds = pd.DataFrame(pred_rows)
    folds = pd.DataFrame(fold_rows)
    filters = pd.DataFrame(filter_rows)
    params = pd.DataFrame(param_rows)
    param_compare = params.merge(old_params.loc[(old_params.experiment_id.isin(sets)) &
        (old_params.model == "Ridge"), ["experiment_id","repeat","fold","best_params"]],
        on=["experiment_id","repeat","fold"],how="outer",indicator=True,
        suffixes=("_safe","_historical"),validate="one_to_one")
    assert len(param_compare)==75 and param_compare._merge.eq('both').all()
    param_compare['same_best_params']=param_compare.best_params_safe.eq(param_compare.best_params_historical)
    key = ["experiment_id","user_id","repeat","fold"]
    historical = pd.concat([old.loc[(old.experiment_id.isin(sets)) & (old.model == "Ridge")],
        old_dummy.loc[(old_dummy.experiment == "Baseline") & (old_dummy.model == "Dummy")]
            .assign(experiment_id="Dummy")], ignore_index=True)
    assert len(historical) == len(preds) == 5500
    joined = preds.merge(historical[key+["y_true","y_pred"]],on=key,how="outer",indicator=True,
                         suffixes=("_safe","_historical"),validate="one_to_one")
    assert joined._merge.eq("both").all() and np.allclose(joined.y_true_safe,joined.y_true_historical,atol=0)
    joined["prediction_difference"] = joined.y_pred_safe - joined.y_pred_historical
    comparison=[]
    for exp,g in joined.groupby("experiment_id"):
        f = folds.loc[folds.experiment_id==exp]
        h = historical.loc[historical.experiment_id==exp]
        h_mae = h.assign(error=(h.y_true-h.y_pred).abs()).groupby(["repeat","fold"]).error.mean().mean()
        comparison.append({"experiment_id":exp,"historical_mean_fold_MAE":h_mae,
            "fold_safe_mean_fold_MAE":f.MAE.mean(),"absolute_MAE_difference":abs(f.MAE.mean()-h_mae),
            "fold_safe_mean_fold_RMSE":f.RMSE.mean(),"fold_safe_mean_fold_R2":f.R2.mean(),
            "n_features_retained_min":filters.loc[filters.experiment_id==exp,"n_retained"].min() if exp!="Dummy" else 0,
            "n_features_retained_max":filters.loc[filters.experiment_id==exp,"n_retained"].max() if exp!="Dummy" else 0,
            "historical_n_final_features":int(old_feature_counts.set_index('experiment_id').loc[exp,'n_final_features']) if exp!="Dummy" else 0,
            "n_changed_best_params":int((~param_compare.loc[param_compare.experiment_id==exp,'same_best_params']).sum()) if exp!="Dummy" else 0,
            "n_changed_predictions":int((g.prediction_difference.abs()>NUMERIC_TOL).sum()),
            "max_abs_prediction_difference":g.prediction_difference.abs().max()})
    comparison = pd.DataFrame(comparison)
    paired=[]
    for candidate,reference in [("E5","E0"),("E5","E7"),("E5","Dummy"),("E7","E0")]:
        x=preds.loc[preds.experiment_id==candidate,key[1:]+["absolute_error"]]
        z=preds.loc[preds.experiment_id==reference,key[1:]+["absolute_error"]]
        j=x.merge(z,on=key[1:],validate="one_to_one",suffixes=("_candidate","_reference"))
        assert len(j)==1375
        delta=j.absolute_error_candidate-j.absolute_error_reference
        paired.append({"candidate":candidate,"reference":reference,
            "pooled_OOF_delta_MAE":delta.mean(),
            "mean_fold_delta_MAE":(j.assign(delta=delta).groupby(["repeat","fold"]).delta.mean().mean()),
            "n_students":j.user_id.nunique(),"n_predictions":len(j)})
    for name,frame in [("remediation_fold_safe_oof.csv",preds),("remediation_fold_safe_folds.csv",folds),
        ("remediation_fold_filter_log.csv",filters),("remediation_fold_safe_params.csv",params),
        ("remediation_fold_comparison.csv",comparison),("remediation_paired_mae.csv",pd.DataFrame(paired))]:
        frame.to_csv(OUT/name,index=False)
    order = comparison.sort_values("fold_safe_mean_fold_MAE").experiment_id.tolist()
    historical_order = comparison.sort_values("historical_mean_fold_MAE").experiment_id.tolist()
    full_rerun = order != historical_order or comparison.absolute_MAE_difference.max() > PRACTICAL_MAE_TOL
    config={"outer_assignments":"outputs/cv_fold_assignments.csv","inner_cv":"KFold(5, shuffle=True, random_state=42)",
        "alpha_grid":ALPHAS,"numeric_tolerance":NUMERIC_TOL,"practical_MAE_tolerance":PRACTICAL_MAE_TOL,
        "historical_ranking":historical_order,"fold_safe_ranking":order,"needs_full_rerun":bool(full_rerun),
        "max_absolute_MAE_difference":float(comparison.absolute_MAE_difference.max()),
        "max_absolute_prediction_difference":float(comparison.max_abs_prediction_difference.max())}
    (OUT/"remediation_fold_config.json").write_text(json.dumps(config,indent=2),encoding="utf-8")
    print(comparison.to_string(index=False), flush=True)
    return config

if __name__ == "__main__":
    main()
