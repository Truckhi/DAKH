"""Summarize final E0-E7 validation without editing historical artifacts.

Run: py notebooks/remediation_final_report.py
Writes outputs/remediation_final_* files only.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'outputs'

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()

def main():
 comp=pd.read_csv(OUT/'remediation_final_comparison.csv')
 clean=pd.read_csv(OUT/'remediation_final_clean_comparison.csv')
 clean_env=json.loads((OUT/'remediation_final_clean_environment.json').read_text(encoding='utf-8'))
 raw=json.loads((OUT/'remediation_raw_summary.json').read_text(encoding='utf-8'))
 seq=json.loads((OUT/'remediation_sequence_summary.json').read_text(encoding='utf-8'))
 provenance=pd.read_csv(OUT/'remediation_raw_provenance_checks.csv')
 assert set(comp.experiment_id)=={f'E{i}' for i in range(8)}
 assert set(clean.experiment_id)==set(comp.experiment_id)
 assert comp.n_oof.eq(1375).all() and comp.n_changed_predictions.eq(0).all()
 assert len(pd.read_csv(OUT/'remediation_final_oof.csv'))==11000
 assert len(pd.read_csv(OUT/'remediation_final_fold_metrics.csv'))==200
 assert len(pd.read_csv(OUT/'remediation_final_filter_log.csv'))==200
 assert len(pd.read_csv(OUT/'remediation_final_best_params.csv'))==200
 assert seq['n_mismatches']==0 and raw['process_feature_mismatches']==0
 prior=pd.read_csv(OUT/'audit_file_manifest.csv')
 hashes=[]
 for row in prior.itertuples():
  # The prior audit notebook hashed itself before its executed copy was saved.
  if Path(row.file_path).name=='09_project_audit.ipynb': continue
  path=ROOT/row.file_path
  observed=digest(path) if path.exists() else ''
  hashes.append({'file_path':row.file_path,'audit_sha256':row.sha256,
    'current_sha256':observed,'status':'PASS' if observed==row.sha256 else 'FAIL'})
 integrity=pd.DataFrame(hashes)
 integrity.to_csv(OUT/'remediation_final_historical_integrity.csv',index=False)
 all_pass=comp.status.eq('PASS').all()
 clean_pass=clean.status.eq('PASS').all() and clean_env['status']=='PASS'
 original_preserved=integrity.status.eq('PASS').all()
 numeric_locked=bool(all_pass and clean_pass and original_preserved)
 # Full raw-to-Phase8 Run All and a separately installed package environment were not executed.
 status={
  'phase7_E0_E7':'PASS' if all_pass else 'FAIL',
  'reproduction_from_verified_features':'PASS' if clean_pass else 'FAIL',
  'clean_workspace_current_python':'PASS' if clean_pass else 'FAIL',
  'independent_python_package_environment':'NOT VERIFIED',
  'full_reproduction_from_raw_data':'NOT VERIFIED',
  'phase7_numeric_results_lockable':'YES WITH LIMITATIONS' if numeric_locked else 'NO',
  'historical_files_preserved':'PASS' if original_preserved else 'FAIL',
  'external_validation':'NOT APPLICABLE: not attempted'}
 (OUT/'remediation_final_status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2),encoding='utf-8')
 issues=[
  {'issue_id':'RF-01','type':'technical verification','status':'RESOLVED FOR PHASE 7','evidence':'E0-E7: 11,000 matched OOF predictions; zero changes >1e-10; 200 best-parameter comparisons and retained counts match','action':'Use locked Phase 7 numerical tables with the fold-safe validation attached'},
  {'issue_id':'RF-02','type':'reproducibility','status':'NOT VERIFIED','evidence':'Clean workspace reproduction from feature CSVs PASS; full raw-to-Phase8 Run All not executed','action':'For end-to-end reproducibility claim, run copied Phase 2-8 notebooks in an isolated workspace with a pinned environment'},
  {'issue_id':'RF-03','type':'documentation','status':'WARNING','evidence':'Current improved data: 128 raw predictors, 125 after constant/duplicate filtering; no 118-column artifact verified','action':'Correct or source the historical 118 claim before manuscript submission'},
  {'issue_id':'RF-04','type':'data limitation','status':'NOT VERIFIED','evidence':'No independent identity key beyond user_id in raw logs','action':'Do not claim semantic identity validation beyond recorded user_id'},
  {'issue_id':'RF-05','type':'data limitation','status':'NOT VERIFIED','evidence':'Proposal workbook has no documented completion timestamp','action':'Describe full-task retrospective prediction; avoid early prediction or post-submission exclusion claims'},
  {'issue_id':'RF-06','type':'study limitation','status':'NOT APPLICABLE','evidence':'No external cohort was tested','action':'State absence of external validation'}]
 pd.DataFrame(issues).to_csv(OUT/'remediation_final_issue_register.csv',index=False)
 table=['| Cấu hình | MAE lịch sử | MAE fold-safe | ΔMAE | Max Δ dự đoán | Dự đoán đổi | Predictor giữ lại | Trạng thái |',
        '|---|---:|---:|---:|---:|---:|---:|---|']
 for r in comp.sort_values('experiment_id').itertuples():
  table.append(f'| {r.experiment_id} | {r.historical_mean_fold_MAE:.9f} | {r.fold_safe_mean_fold_MAE:.9f} | {r.MAE_difference:.2e} | {r.max_abs_OOF_prediction_difference:.2e} | {r.n_changed_predictions} | {r.n_retained_predictors_min} | {r.status} |')
 ranking=comp.sort_values('fold_safe_mean_fold_MAE').experiment_id.tolist()
 clean_max=float(clean.max_abs_prediction_difference.max())
 md=f'''# Xác minh remediation cuối cùng

## Phạm vi và phương pháp

Pipeline Ridge giữ nguyên 275 sinh viên, target `proposal_score`, 25 outer folds trong `cv_fold_assignments.csv`, inner `KFold(5, shuffle=True, random_state=42)`, grid alpha `[0.01, 0.1, 1, 10, 100, 1000]`, nhóm feature B/P/S/A và preprocessing lịch sử. `TrainOnlyFeatureFilter` nằm trong pipeline, nên cả inner và outer fit chỉ dùng X của train. E1/E2/E3/E4/E6 được fit bổ sung; E0/E5/E7 dùng artifact fold-safe Phase 10 đã xác minh. So sánh OOF theo khóa `experiment_id,user_id,repeat,fold`; ngưỡng thay đổi số học là `1e-10`.

## Kết quả E0–E7

{chr(10).join(table)}

Tất cả **{int(comp.status.eq('PASS').sum())}/8 PASS**. Tổng cộng 11.000 OOF predictions được căn khóa; **0 dự đoán thay đổi quá 1e-10**, max sai khác {float(comp.max_abs_OOF_prediction_difference.max()):.3e}; **0 best alpha thay đổi** và số predictor giữ lại khớp lịch sử ở mọi fold. Thứ hạng MAE: {', '.join(ranking)}. E5 vẫn thấp nhất trong tám cấu hình. Vì vậy bước loại constant/duplicate trước outer CV **không làm thay đổi kết quả số học Phase 7 trong dữ liệu và môi trường đã kiểm tra**. Kết luận này không chứng minh mọi preprocessing tương lai đều an toàn.

## Tái lập từ feature đã xác minh

**PASS trong workspace sạch dùng Python hiện tại.** Chỉ tám CSV đầu vào cần thiết và hai file code được sao vào thư mục tạm; cả tám cấu hình được fit lại từ đầu. 11.000 OOF predictions của lượt chạy độc lập khớp lượt remediation gốc; max sai khác {clean_max:.3e}, 0 dự đoán đổi quá 1e-10. Input SHA-256 ở `remediation_final_clean_input_manifest.csv`; interpreter và phiên bản package ở `remediation_final_clean_environment.json`. Workspace tạm được dọn sau khi kiểm tra.

Đây là **reproduction from verified features**. Package được dùng từ Python hiện tại, chưa phải môi trường có bộ package cài đặt độc lập; mục đó **NOT VERIFIED**.

## Tái lập đầy đủ từ raw data

**NOT VERIFIED** cho Run All Phase 2–8 từ raw workbooks trong môi trường sạch. Phase 10 đã quét {raw['trace_rows']:,} trace events, đối chiếu Process/Dialogue/Annotation/target không có sai lệch, và phát lại {seq['valid_sequence_events']:,} event để kiểm tra {seq['n_feature_cells_checked']:,} ô Sequence, 0 sai lệch. Đây là bằng chứng về provenance của các phép tổng hợp đã kiểm tra, chưa thay thế một lần chạy xuyên suốt mọi notebook từ raw.

Không có chứng cứ về join bug trong các kiểm tra đã chạy. Việc `user_id` trong raw log có thực sự thuộc đúng người ngoài hệ thống ghi log không thể xác minh nếu không có khóa danh tính độc lập. File proposal thiếu timestamp hoàn thành, nên không thể xác nhận hay bác bỏ event sau khi nộp bài. Chỉ mô tả dự đoán **hồi cứu từ toàn bộ nhiệm vụ**. Không có external validation.

## Toàn vẹn và việc còn lại

Hash của **{int(integrity.status.eq('PASS').sum())}/{len(integrity)}** file lịch sử khớp manifest audit (loại notebook 09 tự hash trước khi lưu output thực thi). Không chỉnh sửa Phase 2–10, raw data hoặc kết quả Phase 4–8. Cần giải trình phát biểu 118 predictor vì file hiện tại có 128 raw/125 final. Full raw Run All và môi trường package độc lập vẫn chưa xác minh; không gọi các giới hạn dữ liệu này là lỗi code.

**Quyết định:** {'Có thể khóa các con số Phase 7 E0–E7 để viết báo cáo về đánh giá nội bộ hồi cứu, kèm các giới hạn trên.' if numeric_locked else 'Chưa khóa con số Phase 7; xem các kiểm tra FAIL.'} Không khẳng định tái lập đầu cuối từ raw, dự đoán sớm, tác động nhân quả hoặc khả năng tổng quát hóa ngoài FLoRA.
'''
 (OUT/'remediation_final_validation.md').write_text(md,encoding='utf-8')
 print(json.dumps(status,ensure_ascii=False),flush=True)
 return status

if __name__=='__main__': main()
