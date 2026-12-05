"""Streaming raw FLoRA provenance checks.

Run from project root: py notebooks/remediation_raw_provenance.py
Reads all eight trace sheets row by row; writes only outputs/remediation_* files.
"""
from pathlib import Path
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import json
import sys
import numpy as np
import pandas as pd
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parent.parent
RAW=ROOT/'data/raw'; OUT=ROOT/'outputs'
TRACE=['5.2_system_interaction_trace_data_1.xlsx','5.2_system_interaction_trace_data_2.xlsx']
ALIASES={
 'ask_chatbot':['ASK_MULTI_AGENTS','ASK_CHATBOT'],
 'read_feedback':['READ_FEEDBACK_MULTI_AGENTS','READ_FEEDBACK_CHATBOT'],
 'reading':['RELEVANT_READING','READING_MATERIALS'],
 'rereading':['RELEVANT_REREADING','REREADING_MATERIALS'],
 'write':['WRITE_ESSAY'],'paste':['PASTE_TEXT_ESSAY'],'off_task':['OFF_TASK'],
 'annotation_action':['READ_ANNOTATION','EDIT_ANNOTATION','SEARCH_ANNOTATION','CREATE_HIGHLIGHT','CREATE_NOTE','LABEL_ANNOTATION','DELETE_ANNOTATION','OPEN_ANNOTATION','CLOSE_ANNOTATION','OPEN_SEARCH_ANNOTATION'],
 'navigation':['PAGE_NAVIGATION','TABLE_OF_CONTENT']}
MAP={label:group for group,labels in ALIASES.items() for label in labels}

def uid(x):
 if pd.isna(x): return None
 if isinstance(x,(int,np.integer)): return str(x)
 if isinstance(x,(float,np.floating)) and float(x).is_integer(): return str(int(x))
 return str(x).strip() or None

def epoch_ms(x):
 if x is None or str(x).strip()=='': return None
 try:
  s=str(x).strip()
  if s.isdigit(): return int(s)
  t=pd.Timestamp(x)
  return None if pd.isna(t) else int(t.timestamp()*1000)
 except (ValueError,TypeError,OverflowError): return None

def hash_file(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
 return h.hexdigest()

def main():
 roster=pd.read_csv(RAW/'275_student_ids.csv',dtype='string')
 roster_ids=set(roster.user_id.map(uid))
 assert len(roster)==275 and len(roster_ids)==275 and None not in roster_ids
 feat=pd.read_csv(OUT/'features_improved.csv',dtype={'user_id':'string'}).set_index('user_id')
 base=pd.read_csv(OUT/'features_baseline.csv',dtype={'user_id':'string'}).set_index('user_id')
 assert set(feat.index)==set(base.index)==roster_ids
 checks=[]; counts=defaultdict(Counter); total=Counter(); rawlabels=defaultdict(set)
 valid_ts=Counter(); missing_ts=Counter(); missing_action=Counter(); outside=Counter()
 sheet_rows=[]; first_hashes=set(); cross_duplicates=0; duplicate_examples=[]
 # Full-row fingerprints are used only to detect exact cross-file repetition.
 # A 128-bit digest collision is theoretically possible; findings remain diagnostic.
 for file_no,filename in enumerate(TRACE):
  with closing(load_workbook(RAW/filename,read_only=True,data_only=True)) as wb:
   for sheet in wb.worksheets:
    rows=sheet.iter_rows(values_only=True); header=list(next(rows))
    idx={k:header.index(k) for k in ['user_id','log_trace_time','learning_action_label']}
    n=0; bad=0; unlisted=0
    for row in rows:
     n+=1
     u=uid(row[idx['user_id']]); label=str(row[idx['learning_action_label']] or '').strip()
     if u is None or u not in roster_ids:
      unlisted+=1; outside[u or '<missing>']+=1
     else:
      total[u]+=1; counts[u][MAP.get(label,'other_action')]+=1
      if label: rawlabels[u].add(label)
      else: missing_action[u]+=1
      if epoch_ms(row[idx['log_trace_time']]) is None: missing_ts[u]+=1; bad+=1
      elif label: valid_ts[u]+=1
     sig=hashlib.blake2b(repr(row).encode('utf-8',errors='surrogatepass'),digest_size=16).digest()
     if file_no==0: first_hashes.add(sig)
     elif sig in first_hashes:
      cross_duplicates+=1
      if len(duplicate_examples)<5: duplicate_examples.append({'file':filename,'sheet':sheet.title,'row':n+1,'user_id':u,'timestamp':str(row[idx['log_trace_time']]),'action':label})
    sheet_rows.append({'file':filename,'sheet':sheet.title,'rows_scanned':n,'invalid_timestamps':bad,'ids_outside_roster':unlisted})
    print(filename,sheet.title,n,'rows',flush=True)
  if file_no==0: print('File 1 fingerprints:',len(first_hashes),flush=True)
 first_hashes.clear()
 checks.append({'check':'trace complete scan','status':'VERIFIED','observed':str(sum(x['rows_scanned'] for x in sheet_rows))+' rows across 8 sheets','evidence':'openpyxl read_only iteration of both raw trace workbooks'})
 checks.append({'check':'trace IDs outside 275 roster','status':'PASS' if not outside else 'FAIL','observed':json.dumps(dict(outside)),'evidence':'all trace rows scanned'})
 checks.append({'check':'exact full-row duplicate across trace workbooks','status':'PASS' if cross_duplicates==0 else 'WARNING','observed':cross_duplicates,'evidence':json.dumps(duplicate_examples)})
 rows=[]
 for u in sorted(roster_ids):
  f=feat.loc[u]
  actual={'total_system_actions':total[u], 'action_diversity':len(rawlabels[u]),
          'raw_sequence_events':valid_ts[u]}
  for group in list(ALIASES)+['other_action']:
   actual[group+'_count']=counts[u][group]
   actual[group+'_ratio']=counts[u][group]/total[u] if total[u] else 0.0
  for name,(numer,denom) in {
   'read_feedback_per_ask':('read_feedback_count','ask_chatbot_count'),
   'write_per_ask':('write_count','ask_chatbot_count'),
   'paste_per_ask':('paste_count','ask_chatbot_count'),
   'paste_per_write':('paste_count','write_count'),
   'rereading_per_reading':('rereading_count','reading_count')}.items():
   actual[name]=actual[numer]/actual[denom] if actual[denom] else 0.0
  for col,value in actual.items():
   observed=float(f[col])
   if not np.isclose(value,observed,atol=1e-9,rtol=1e-12,equal_nan=True):
    rows.append({'user_id':u,'feature':col,'raw_recomputed':value,'saved':observed,'absolute_difference':abs(value-observed)})
 checks.append({'check':'trace process counts, ratios, valid-event counts','status':'PASS' if not rows else 'FAIL',
  'observed':f'{len(rows)} mismatches across 275 students','evidence':'outputs/remediation_raw_feature_mismatches.csv'})
 pd.DataFrame(rows,columns=['user_id','feature','raw_recomputed','saved','absolute_difference']).to_csv(OUT/'remediation_raw_feature_mismatches.csv',index=False)
 pd.DataFrame(sheet_rows).to_csv(OUT/'remediation_raw_trace_sheets.csv',index=False)
 # Independent dialogue, writing, annotation and target/roster checks.
 dialogue=pd.read_excel(RAW/'5.1_dialogue data.xlsx',usecols=['user_id','user_utterance_text','user_ask_time','chatbot_utterance_time'])
 dialogue.user_id=dialogue.user_id.map(uid)
 proposal=pd.read_excel(RAW/'5.4_proposal_and_score.xlsx',usecols=['user_id','proposal_score'])
 proposal.user_id=proposal.user_id.map(uid)
 ann=pd.read_excel(RAW/'5.8_annotation_log_cleaned.xlsx',usecols=['user_id','annotation_log_time'])
 ann.user_id=ann.user_id.map(uid)
 dialogue_counts=dialogue.groupby('user_id').size(); ann_counts=ann.groupby('user_id').size()
 d_mismatch=[]; a_mismatch=[]; score_mismatch=[]
 for u in roster_ids:
  if dialogue_counts.get(u,0)!=base.loc[u,'total_prompts']: d_mismatch.append(u)
  if ann_counts.get(u,0)!=feat.loc[u,'annotation_count']: a_mismatch.append(u)
  if float(proposal.set_index('user_id').loc[u,'proposal_score'])!=float(feat.loc[u,'proposal_score']): score_mismatch.append(u)
 checks.extend([
  {'check':'dialogue user counts','status':'PASS' if not d_mismatch else 'FAIL','observed':f'{len(dialogue)} rows; {len(d_mismatch)} student mismatches','evidence':'raw dialogue versus features_baseline.total_prompts'},
  {'check':'annotation user counts','status':'PASS' if not a_mismatch else 'FAIL','observed':f'{len(ann)} rows; {len(a_mismatch)} student mismatches','evidence':'raw annotation versus features_improved.annotation_count'},
  {'check':'proposal target join','status':'PASS' if len(proposal)==275 and proposal.user_id.is_unique and not score_mismatch else 'FAIL','observed':f'{len(proposal)} rows; {len(score_mismatch)} mismatches','evidence':'raw proposal versus features_improved.proposal_score'}])
 # Writing log has no predictors in Phase 4; scan its user ownership and timestamp validity.
 writing_rows=0; writing_outside=Counter(); writing_bad_time=0; writing_by_user=Counter()
 with closing(load_workbook(RAW/'5.3_writing_log.xlsx',read_only=True,data_only=True)) as wb:
  for sheet in wb.worksheets:
   it=sheet.iter_rows(values_only=True); head=list(next(it)); iu=head.index('user_id'); itime=head.index('writing_log_time')
   for row in it:
    writing_rows+=1; u=uid(row[iu])
    if u not in roster_ids: writing_outside[u or '<missing>']+=1
    else: writing_by_user[u]+=1
    if epoch_ms(row[itime]) is None: writing_bad_time+=1
 checks.append({'check':'writing log ID and timestamp scan','status':'PASS' if not writing_outside else 'WARNING',
  'observed':json.dumps({'rows':writing_rows,'outside_ids':dict(writing_outside),'invalid_timestamps':writing_bad_time}),
  'evidence':'full streaming scan of raw writing workbook; writing content is not a predictor'})
 # Saved sequence ratio arithmetic can be checked, but event order and sequence counts are not replayed here.
 seq_bad=[]
 for col in feat.columns:
  if not col.endswith('_ratio') or not any(col.startswith(stem) for stem in ['ask_to_','feedback_to_','reading_to_','rereading_to_','write_to_','ask_feedback_']): continue
  stem=col[:-6]; numer=stem+'_count'
  if numer not in feat: continue
  if stem.startswith('ask_feedback_'): denom='ask_to_feedback_count'
  elif stem=='reading_ask_feedback': denom='reading_to_ask_count'
  else:
   source={'ask':'ask_chatbot','feedback':'read_feedback','reading':'reading','rereading':'rereading','write':'write'}.get(stem.split('_to_')[0])
   denom='collapsed_'+source+'_count' if source else None
  if not denom or denom not in feat: continue
  expected=feat[numer].div(feat[denom].replace(0,np.nan)).fillna(0)
  if not np.allclose(expected,feat[col],atol=1e-10): seq_bad.append(col)
 checks.append({'check':'saved sequence ratio denominators','status':'PASS' if not seq_bad else 'FAIL','observed':json.dumps(seq_bad),
  'evidence':'arithmetic check against saved collapsed-state counts; raw event order not replayed'})
 checks.extend([
  {'check':'sequence ordering and equal-timestamp tie break','status':'NOT VERIFIED','observed':'Phase 4 code orders by user_id, ts, ordinal; independent full replay not performed','evidence':'notebooks/04_feature_engineering.ipynb code cell 6'},
  {'check':'cross-student semantic ownership','status':'NOT VERIFIED','observed':'Raw records carry user_id only; no independent identity key to detect mislabeled source records','evidence':'raw workbook schemas'},
  {'check':'events after task completion','status':'NOT VERIFIED','observed':'proposal workbook has no submission/completion timestamp; full-task retrospective context only','evidence':'raw proposal schema and Phase 4 feature definitions'}])
 pd.DataFrame(checks).to_csv(OUT/'remediation_raw_provenance_checks.csv',index=False)
 manifest=[]
 for name in ['275_student_ids.csv','5.1_dialogue data.xlsx',*TRACE,'5.3_writing_log.xlsx','5.4_proposal_and_score.xlsx','5.8_annotation_log_cleaned.xlsx']:
  p=RAW/name; manifest.append({'file_path':str(p.relative_to(ROOT)),'size_bytes':p.stat().st_size,'sha256':hash_file(p)})
 pd.DataFrame(manifest).to_csv(OUT/'remediation_raw_manifest.csv',index=False)
 summary={'trace_rows':sum(x['rows_scanned'] for x in sheet_rows),'trace_ids_outside_roster':dict(outside),
  'cross_file_exact_row_duplicates':cross_duplicates,'cross_file_duplicate_examples':duplicate_examples,
  'process_feature_mismatches':len(rows),'dialogue_count_mismatches':len(d_mismatch),
  'annotation_count_mismatches':len(a_mismatch),'target_mismatches':len(score_mismatch),
  'writing_rows':writing_rows,'writing_ids_outside_roster':dict(writing_outside),
  'invalid_trace_timestamps':sum(x['invalid_timestamps'] for x in sheet_rows),
  'invalid_writing_timestamps':writing_bad_time,'sequence_ratio_mismatches':seq_bad,
  'limitations':['sequence counts not independently replayed','no independent source identity key','no task completion timestamp']}
 (OUT/'remediation_raw_summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8')
 print(json.dumps(summary,ensure_ascii=False),flush=True)
 return summary

if __name__=='__main__': main()
