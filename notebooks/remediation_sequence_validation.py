"""Independent full sequence replay with compact arrays and train-independent ordering.

Run: py notebooks/remediation_sequence_validation.py
Reads both trace workbooks in streaming mode, then sorts compact event arrays
by (student, timestamp, source ordinal). Writes outputs/remediation_* only.
"""
from array import array
from collections import Counter, deque
from contextlib import closing
from pathlib import Path
import json
import numpy as np
import pandas as pd
from openpyxl import load_workbook
from remediation_raw_provenance import TRACE, MAP, uid, epoch_ms

ROOT=Path(__file__).resolve().parent.parent; RAW=ROOT/'data/raw'; OUT=ROOT/'outputs'
GROUPS=list(dict.fromkeys(MAP.values()))+['other_action']
GROUP_ID={g:i for i,g in enumerate(GROUPS)}
BIGRAMS={
 ('ask_chatbot','read_feedback'):'ask_to_feedback',
 ('read_feedback','write'):'feedback_to_write',
 ('ask_chatbot','paste'):'ask_to_paste',
 ('reading','ask_chatbot'):'reading_to_ask',
 ('rereading','ask_chatbot'):'rereading_to_ask',
 ('read_feedback','ask_chatbot'):'feedback_to_ask',
 ('write','ask_chatbot'):'write_to_ask',
 ('read_feedback','reading'):'feedback_to_reading',
 ('reading','write'):'reading_to_write'}
TRIGRAMS={
 ('ask_chatbot','read_feedback','write'):'ask_feedback_write',
 ('ask_chatbot','read_feedback','ask_chatbot'):'ask_feedback_ask',
 ('reading','ask_chatbot','read_feedback'):'reading_ask_feedback',
 ('ask_chatbot','read_feedback','paste'):'ask_feedback_paste'}

def main():
 ids=sorted(pd.read_csv(RAW/'275_student_ids.csv',dtype='string').user_id.map(uid))
 id_idx={u:i for i,u in enumerate(ids)}
 users=array('H'); times=array('q'); ordinals=array('I'); actions=array('B')
 all_rows=0; missing_ts=0; missing_label=0
 for filename in TRACE:
  with closing(load_workbook(RAW/filename,read_only=True,data_only=True)) as wb:
   for sheet in wb.worksheets:
    it=sheet.iter_rows(values_only=True); header=list(next(it))
    iu=header.index('user_id'); itime=header.index('log_trace_time'); ia=header.index('learning_action_label')
    n=0
    for row in it:
     all_rows+=1; n+=1
     u=uid(row[iu]); label=str(row[ia] or '').strip(); ts=epoch_ms(row[itime])
     if ts is None: missing_ts+=1
     if not label: missing_label+=1
     if u in id_idx and ts is not None and label:
      users.append(id_idx[u]); times.append(ts); ordinals.append(all_rows)
      actions.append(GROUP_ID[MAP.get(label,'other_action')])
    print('sequence loaded',filename,sheet.title,n,flush=True)
 user_arr=np.frombuffer(users,dtype=np.uint16)
 time_arr=np.frombuffer(times,dtype=np.int64)
 ord_arr=np.frombuffer(ordinals,dtype=np.uint32)
 act_arr=np.frombuffer(actions,dtype=np.uint8)
 order=np.lexsort((ord_arr,time_arr,user_arr))
 print('sequence sort complete',len(order),flush=True)
 state={u:{'raw':0,'collapsed':0,'first_ts':None,'last_ts':None,'gap_sum':0,'gap_n':0,'ties':0,
           'collapsed_groups':Counter(),'patterns':Counter()} for u in ids}
 current=None; recent=deque(maxlen=3)
 for j in order:
  u=ids[int(user_arr[j])]; ts=int(time_arr[j]); action=GROUPS[int(act_arr[j])]
  if u!=current: current=u; recent.clear()
  s=state[u]
  s['raw']+=1
  if s['first_ts'] is None: s['first_ts']=ts
  if s['last_ts'] is not None:
   s['gap_sum']+=ts-s['last_ts']; s['gap_n']+=1
   if ts==s['last_ts']: s['ties']+=1
  s['last_ts']=ts
  if recent and recent[-1]==action: continue
  s['collapsed']+=1; s['collapsed_groups'][action]+=1; recent.append(action)
  if len(recent)>=2:
   key=BIGRAMS.get(tuple(list(recent)[-2:]))
   if key:s['patterns'][key]+=1
  if len(recent)==3:
   key=TRIGRAMS.get(tuple(recent))
   if key:s['patterns'][key]+=1
 feat=pd.read_csv(OUT/'features_improved.csv',dtype={'user_id':'string'}).set_index('user_id')
 mismatch=[]; tie_rows=[]; checks=0
 for u in ids:
  s=state[u]; f=feat.loc[u]; actual={'raw_sequence_events':s['raw'],'collapsed_sequence_events':s['collapsed'],
   'sequence_reduction_pct':100*(s['raw']-s['collapsed'])/s['raw'] if s['raw'] else 0,
   'task_duration_minutes':(s['last_ts']-s['first_ts'])/60000 if s['raw'] else np.nan,
   'avg_event_gap_seconds':s['gap_sum']/s['gap_n']/1000 if s['gap_n'] else np.nan}
  for group in GROUPS: actual['collapsed_'+group+'_count']=s['collapsed_groups'][group]
  for pattern,stem in {**BIGRAMS,**TRIGRAMS}.items():
   count=s['patterns'][stem]; actual[stem+'_count']=count
   if len(pattern)==2: denom=s['collapsed_groups'][pattern[0]]
   else: denom=s['patterns'][BIGRAMS[pattern[:2]]]
   actual[stem+'_ratio']=count/denom if denom else 0.0
  for col,v in actual.items():
   checks+=1
   observed=float(f[col])
   if not np.isclose(v,observed,rtol=1e-10,atol=1e-9,equal_nan=True):
    mismatch.append({'user_id':u,'feature':col,'recomputed':v,'saved':observed})
  if s['ties']: tie_rows.append({'user_id':u,'equal_timestamp_adjacent_pairs':s['ties']})
 pd.DataFrame(mismatch,columns=['user_id','feature','recomputed','saved']).to_csv(OUT/'remediation_sequence_mismatches.csv',index=False)
 pd.DataFrame(tie_rows,columns=['user_id','equal_timestamp_adjacent_pairs']).to_csv(OUT/'remediation_sequence_ties.csv',index=False)
 result={'total_trace_rows':all_rows,'valid_sequence_events':len(order),'invalid_timestamps':missing_ts,
  'missing_action_labels':missing_label,'equal_timestamp_adjacent_pairs':sum(r['equal_timestamp_adjacent_pairs'] for r in tie_rows),
  'students_with_ties':len(tie_rows),'n_feature_cells_checked':checks,'n_mismatches':len(mismatch),
  'status':'PASS' if not mismatch else 'FAIL',
  'order':'user_id, parsed timestamp milliseconds, global source row ordinal across both workbooks'}
 (OUT/'remediation_sequence_summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result),flush=True)
 return result

if __name__=='__main__': main()
