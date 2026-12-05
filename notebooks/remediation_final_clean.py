"""Reproduce E0-E7 from verified feature CSVs in a temporary clean workspace.

Run: py notebooks/remediation_final_clean.py
The temporary workspace contains only code and required feature-level inputs.
It uses the current Python packages; it does not claim a separately installed env
or full Phase 2-8 reproduction from raw workbooks.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import shutil
import subprocess
import sys
import importlib.metadata as md
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'outputs'
INPUTS=['features_baseline.csv','features_improved.csv','feature_dictionary.csv',
        'cv_fold_assignments.csv','phase7_oof_predictions.csv','phase7_best_params.csv',
        'phase7_feature_group_audit.csv','phase7_feature_membership_audit.csv']

def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()

def main():
 assert (OUT/'remediation_final_comparison.csv').exists()
 original=pd.read_csv(OUT/'remediation_final_oof.csv',dtype={'user_id':'string'})
 rows=[]
 with TemporaryDirectory(prefix='remediation_final_clean_',dir=ROOT) as tmp:
  work=Path(tmp).resolve()
  if ROOT.resolve() not in work.parents: raise RuntimeError('Temporary directory outside project')
  (work/'notebooks').mkdir(); (work/'outputs').mkdir()
  for name in ['remediation_final_all.py','remediation_fold_safe.py']:
   shutil.copy2(ROOT/'notebooks'/name,work/'notebooks'/name)
  for name in INPUTS:
   src=OUT/name; dst=work/'outputs'/name
   shutil.copy2(src,dst)
   assert digest(src)==digest(dst)
   rows.append({'input_file':name,'sha256':digest(src),'copied_bytes':dst.stat().st_size})
  subprocess.run([sys.executable,str(work/'notebooks/remediation_final_all.py'),'--all'],
                 cwd=work,check=True)
  fresh=pd.read_csv(work/'outputs/remediation_final_oof.csv',dtype={'user_id':'string'})
  key=['experiment_id','user_id','repeat','fold']
  joined=original[key+['y_true','y_pred']].merge(fresh[key+['y_true','y_pred']],
          on=key,how='outer',indicator=True,suffixes=('_original','_clean'),validate='one_to_one')
  assert len(joined)==11000 and joined._merge.eq('both').all()
  assert np.array_equal(joined.y_true_original,joined.y_true_clean)
  diff=(joined.y_pred_original-joined.y_pred_clean).abs()
  compare=pd.DataFrame({'experiment_id':joined.experiment_id,'abs_prediction_difference':diff})
  summary=compare.groupby('experiment_id').agg(n_oof=('abs_prediction_difference','size'),
      max_abs_prediction_difference=('abs_prediction_difference','max'),
      n_changed_predictions=('abs_prediction_difference',lambda x:int((x>1e-10).sum()))).reset_index()
  summary['status']=np.where(summary.n_changed_predictions.eq(0),'PASS','FAIL')
  summary.to_csv(OUT/'remediation_final_clean_comparison.csv',index=False)
  config={'workspace':'isolated temporary directory containing only listed feature-level inputs and two code files',
      'python_executable':sys.executable,'python_prefix':sys.prefix,
      'packages':{name:md.version(name) for name in ['numpy','pandas','scikit-learn','scipy']},
      'separately_installed_packages':False,'raw_workbooks_in_clean_workspace':False,
      'n_inputs':len(INPUTS),'n_oof_compared':len(joined),
      'max_abs_prediction_difference':float(diff.max()),
      'status':'PASS' if summary.status.eq('PASS').all() else 'FAIL'}
  (OUT/'remediation_final_clean_environment.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
 pd.DataFrame(rows).to_csv(OUT/'remediation_final_clean_input_manifest.csv',index=False)
 print(summary.to_string(index=False),flush=True)
 print('Clean feature-level workspace:',config['status'],flush=True)
 return config

if __name__=='__main__': main()
