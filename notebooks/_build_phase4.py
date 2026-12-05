import nbformat as nbf
from pathlib import Path

nb = nbf.v4.new_notebook()
cells = []
def M(s): cells.append(nbf.v4.new_markdown_cell(s.strip()))
def C(s): cells.append(nbf.v4.new_code_cell(s.strip()))

M("""
# Phase 4 – Feature Engineering
Đơn vị phân tích: một sinh viên trên một dòng. Notebook chỉ đọc data/raw; các CSV được tạo trong outputs. Không huấn luyện mô hình, chuẩn hóa toàn tập hoặc điền thiếu toàn cục.
""")
M("## 4.1 Load and validate data")
C("""
from pathlib import Path
from collections import Counter, defaultdict, deque
from contextlib import closing
import re
import sqlite3
import tempfile

import numpy as np
import pandas as pd
from IPython.display import display, Markdown
from openpyxl import load_workbook

ROOT = next((p for p in (Path.cwd(), Path.cwd().parent) if (p / "data" / "raw").is_dir()), None)
if ROOT is None:
    raise FileNotFoundError("data/raw")
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
FILES = {
    "ids": "275_student_ids.csv",
    "dialogue": "5.1_dialogue data.xlsx",
    "trace_1": "5.2_system_interaction_trace_data_1.xlsx",
    "trace_2": "5.2_system_interaction_trace_data_2.xlsx",
    "proposal": "5.4_proposal_and_score.xlsx",
    "bio": "5.5_pre-task_biographic_survey.xlsx",
    "prior": "5.6_pre-prio_knowledge_survey.xlsx",
    "annotation": "5.8_annotation_log_cleaned.xlsx",
}
assert all((RAW / f).is_file() for f in FILES.values())

def uid(value):
    if pd.isna(value):
        return None
    if isinstance(value, (int, np.integer)):
        return str(value)
    if isinstance(value, (float, np.floating)) and float(value).is_integer():
        return str(int(value))
    text = str(value).strip()
    return text or None

def safe_div(numer, denom):
    # Không quan sát được cơ hội ở mẫu số: quy ước tỷ lệ bằng 0.
    return numer / denom if denom else 0.0

dictionary = []
def register(name, group, source, column, formula, description, kind="count",
             expected=">=0", missing="0 if no source event", membership="improved",
             notes=""):
    dictionary.append(dict(feature_name=name, feature_group=group,
        source_dataset=source, source_column=column, aggregation="student-level",
        formula=formula, description=description, feature_type=kind,
        expected_range=expected, missing_handling=missing,
        baseline_or_improved=membership, notes=notes))

students = pd.read_csv(RAW / FILES["ids"], dtype={"user_id": "string"})
students["user_id"] = students["user_id"].map(uid)
assert len(students) == 275 and students.user_id.is_unique and students.user_id.notna().all()
base_ids = students[["user_id"]].copy()
id_set = set(base_ids.user_id)
proposal = pd.read_excel(RAW / FILES["proposal"], usecols=["user_id", "proposal_score"])
proposal["user_id"] = proposal.user_id.map(uid)
assert proposal.user_id.notna().all() and proposal.user_id.is_unique
assert len(proposal) == 275 and set(proposal.user_id) == id_set
raw_score = proposal.proposal_score
proposal["proposal_score"] = pd.to_numeric(raw_score, errors="coerce")
assert not (raw_score.notna() & proposal.proposal_score.isna()).any()
dialogue = pd.read_excel(RAW / FILES["dialogue"], usecols=[
    "user_id", "user_utterance_text", "user_ask_time", "user_utterance_code",
    "chatbot_utterance_time", "chatbot_utterance_code"])
dialogue["user_id"] = dialogue.user_id.map(uid)
assert set(dialogue.user_id.dropna()) <= id_set
for col in ["user_ask_time", "chatbot_utterance_time"]:
    dialogue[col] = pd.to_datetime(dialogue[col], errors="coerce")
    print(col, "missing/invalid:", int(dialogue[col].isna().sum()),
          "dtype:", dialogue[col].dtype)
print("Proposal users:", proposal.user_id.nunique(),
      "| missing target:", proposal.proposal_score.isna().sum(),
      "| dialogue users:", dialogue.user_id.nunique(),
      "| missing dialogue IDs:", dialogue.user_id.isna().sum())
print("Unique user_utterance_code:")
display(pd.DataFrame({"label": sorted(dialogue.user_utterance_code.dropna().unique())}))
print("Unique chatbot_utterance_code:")
display(pd.DataFrame({"label": sorted(dialogue.chatbot_utterance_code.dropna().unique())}))
print("Validation: 275 IDs duy nhất; target numeric; nguồn dialogue chỉ chứa ID tham chiếu.")
""")
M("## 4.2 Baseline – Dialogue and prompt features")
C("""
d = dialogue.dropna(subset=["user_id"]).copy()
d["prompt_words"] = d.user_utterance_text.fillna("").astype(str).str.split().str.len()
d["prompt_chars"] = d.user_utterance_text.fillna("").astype(str).str.len()
base = d.groupby("user_id").size().rename("total_prompts").to_frame()
base["total_chatbot_responses"] = d.chatbot_utterance_time.notna().groupby(d.user_id).sum()
for field, stem in [("prompt_words", "prompt_length_words"),
                    ("prompt_chars", "prompt_length_chars")]:
    g = d.groupby("user_id")[field]
    for agg in ["mean", "median", "max"]:
        name = {"mean": "avg", "median": "median", "max": "max"}[agg] + "_" + stem
        base[name] = getattr(g, agg)()
        register(name, "dialogue_length", "dialogue", "user_utterance_text",
                 agg + "(" + field + ")", "Độ dài prompt", "numeric",
                 ">=0", "NaN if no prompt", "baseline")
for name, col in [("total_prompts", "user_utterance_text"),
                  ("total_chatbot_responses", "chatbot_utterance_time")]:
    register(name, "dialogue_volume", "dialogue", col, "count(events)",
             "Số lượt tương tác", membership="baseline")

def slug(value):
    return re.sub(r"[^a-z0-9]+", "_", value.lower()).strip("_")

# user_utterance_code là một nhãn cho mỗi prompt; giữ nhãn thực tế, không đoán nhãn.
user_labels = sorted(d.user_utterance_code.dropna().unique())
for label in user_labels:
    stem = slug(label)
    n = "intent_" + stem + "_count"
    base[n] = d.user_utterance_code.eq(label).groupby(d.user_id).sum()
    base["intent_" + stem + "_ratio"] = base[n].div(base.total_prompts.replace(0, np.nan)).fillna(0)
    register(n, "dialogue_intent", "dialogue", "user_utterance_code",
             "count(label=" + label + ")", "Số prompt thuộc nhãn " + label,
             membership="baseline")
    register("intent_" + stem + "_ratio", "dialogue_intent", "dialogue",
             "user_utterance_code", n + " / total_prompts", "Tỷ lệ prompt thuộc nhãn " + label,
             "ratio", "[0,1]", membership="baseline")

# Một phản hồi có thể có nhiều mã phân cách bằng dấu phẩy.
bot_tokens = d.chatbot_utterance_code.fillna("").astype(str).str.split(",")
bot_labels = sorted({x.strip() for row in bot_tokens for x in row if x.strip()})
print("Atomic chatbot response labels:", bot_labels)
for label in bot_labels:
    stem = slug(label)
    n = "response_" + stem + "_count"
    mask = bot_tokens.map(lambda row: label in [x.strip() for x in row])
    base[n] = mask.groupby(d.user_id).sum()
    base["response_" + stem + "_ratio"] = base[n].div(base.total_prompts.replace(0, np.nan)).fillna(0)
    register(n, "dialogue_response", "dialogue", "chatbot_utterance_code",
             "count(responses containing " + label + ")", "Số phản hồi mang mã " + label,
             membership="baseline")
    register("response_" + stem + "_ratio", "dialogue_response", "dialogue",
             "chatbot_utterance_code", n + " / total_prompts", "Tỷ lệ phản hồi mang mã " + label,
             "ratio", "[0,1]", membership="baseline")
for user, sub in d.groupby("user_id"):
    times = sub.user_ask_time.dropna().sort_values()
    all_times = pd.concat([sub.user_ask_time, sub.chatbot_utterance_time]).dropna()
    gaps = times.diff().dt.total_seconds().dropna()
    gaps = gaps[gaps >= 0]
    base.loc[user, "dialogue_duration_minutes"] = (all_times.max() - all_times.min()).total_seconds() / 60 if len(all_times) else np.nan
    for metric, value in [("avg", gaps.mean()), ("median", gaps.median()), ("max", gaps.max())]:
        base.loc[user, metric + "_time_between_prompts_seconds"] = value
for name in ["dialogue_duration_minutes", "avg_time_between_prompts_seconds",
             "median_time_between_prompts_seconds", "max_time_between_prompts_seconds"]:
    register(name, "dialogue_time", "dialogue", "user_ask_time; chatbot_utterance_time",
             "sorted timestamp span/gap", "Thời gian quan sát từ dialogue; không đồng nghĩa engagement",
             "numeric", ">=0", "NaN if insufficient timestamps", "baseline")
base = base_ids.merge(base.reset_index(), on="user_id", how="left")
count_cols = [c for c in base if c.endswith("_count") or c in ["total_prompts", "total_chatbot_responses"]]
base[count_cols] = base[count_cols].fillna(0).astype("int64")
ratio_cols = [c for c in base if c.endswith("_ratio")]
base[ratio_cols] = base[ratio_cols].fillna(0)
print("Baseline dialogue features:", base.shape[1] - 1, "| students without prompts:", int((base.total_prompts == 0).sum()))
display(base.head(3))
""")
M("## 4.3–4.5 System process, ratios and timestamps")
C("""
# Lưu tối thiểu ID, timestamp, thứ tự gốc và action trên đĩa; không giữ log 7,5 triệu dòng trong RAM.
def epoch_ms(value):
    if value is None or str(value).strip() == "":
        return None
    try:
        text = str(value).strip()
        if text.isdigit():
            return int(text)
        stamp = pd.Timestamp(value)
        return None if pd.isna(stamp) else int(stamp.timestamp() * 1000)
    except (ValueError, TypeError, OverflowError):
        return None

trace_files = [FILES["trace_1"], FILES["trace_2"]]
raw_actions = Counter()
raw_categories = Counter()
raw_by_user = defaultdict(Counter)
total_by_user = Counter()
bad_timestamps = 0
out_of_order = 0
missing_action = 0
rows_seen = 0
# SQLite đóng trước khi TemporaryDirectory cleanup, kể cả khi cell lỗi.
with tempfile.TemporaryDirectory(prefix="flora_phase4_") as temp_dir:
    with closing(sqlite3.connect(str(Path(temp_dir) / "events.sqlite"))) as db:
        db.execute("PRAGMA journal_mode=OFF")
        db.execute("PRAGMA synchronous=OFF")
        db.execute("PRAGMA cache_size=-65536")
        db.execute("CREATE TABLE events (user_id TEXT, ts INTEGER, ordinal INTEGER, action TEXT)")
        batch = []
        for filename in trace_files:
            with load_workbook(RAW / filename, read_only=True, data_only=True) as wb:
                for sheet in wb.worksheets:
                    iterator = sheet.iter_rows(values_only=True)
                    cols = list(next(iterator))
                    assert all(x in cols for x in ["user_id", "log_trace_time",
                                  "learning_action_label", "action_category_label"])
                    idx = {c: cols.index(c) for c in ["user_id", "log_trace_time",
                            "learning_action_label", "action_category_label"]}
                    prior_ts = None
                    sheet_rows = 0
                    for row in iterator:
                        rows_seen += 1
                        sheet_rows += 1
                        user = uid(row[idx["user_id"]])
                        if user is None:
                            continue
                        if user not in id_set:
                            raise ValueError("Trace contains ID outside reference: " + user)
                        label = str(row[idx["learning_action_label"]] or "").strip()
                        category = str(row[idx["action_category_label"]] or "").strip()
                        ts = epoch_ms(row[idx["log_trace_time"]])
                        bad_timestamps += ts is None
                        missing_action += not label
                        if ts is not None and prior_ts is not None and ts < prior_ts:
                            out_of_order += 1
                        if ts is not None:
                            prior_ts = ts
                        raw_actions[label] += 1
                        raw_categories[category] += 1
                        raw_by_user[user][label] += 1
                        total_by_user[user] += 1
                        # Chỉ event có timestamp mới được dùng trong sequence.
                        if ts is not None and label:
                            batch.append((user, ts, rows_seen, label))
                        if len(batch) >= 20000:
                            db.executemany("INSERT INTO events VALUES (?,?,?,?)", batch)
                            batch.clear()
                    print(filename, sheet.title, "rows:", sheet_rows)
        if batch:
            db.executemany("INSERT INTO events VALUES (?,?,?,?)", batch)
        db.commit()
        print("Unique learning_action_label:")
        display(pd.DataFrame(raw_actions.most_common(), columns=["label", "events"]))
        print("Unique action_category_label:")
        display(pd.DataFrame(raw_categories.most_common(), columns=["label", "events"]))

        # Mapping chỉ nhận nhãn đã quan sát, ghi rõ raw label -> nhóm phân tích.
        aliases = {
            "ask_chatbot": ["ASK_MULTI_AGENTS", "ASK_CHATBOT"],
            "read_feedback": ["READ_FEEDBACK_MULTI_AGENTS", "READ_FEEDBACK_CHATBOT"],
            "reading": ["RELEVANT_READING", "READING_MATERIALS"],
            "rereading": ["RELEVANT_REREADING", "REREADING_MATERIALS"],
            "write": ["WRITE_ESSAY"],
            "paste": ["PASTE_TEXT_ESSAY"],
            "off_task": ["OFF_TASK"],
            "annotation_action": ["READ_ANNOTATION", "EDIT_ANNOTATION", "SEARCH_ANNOTATION",
                "CREATE_HIGHLIGHT", "CREATE_NOTE", "LABEL_ANNOTATION", "DELETE_ANNOTATION",
                "OPEN_ANNOTATION", "CLOSE_ANNOTATION", "OPEN_SEARCH_ANNOTATION"],
            "navigation": ["PAGE_NAVIGATION", "TABLE_OF_CONTENT"],
        }
        action_map = {label: group for group, labels in aliases.items()
                      for label in labels if label in raw_actions}
        display(pd.DataFrame(sorted(action_map.items()), columns=["actual_label", "analysis_group"]))
        assert all(g in action_map.values() for g in
                   ["ask_chatbot", "read_feedback", "reading", "rereading", "write", "paste"])
        groups = list(aliases) + ["other_action"]
        process = base_ids.copy().set_index("user_id")
        process["total_system_actions"] = pd.Series(total_by_user).reindex(process.index).fillna(0).astype(int)
        process["action_diversity"] = pd.Series(
            {u: len([x for x in counts if x]) for u, counts in raw_by_user.items()}
        ).reindex(process.index).fillna(0).astype(int)
        for group in groups:
            counts = {u: sum(n for label, n in actions.items()
                if (action_map.get(label, "other_action") if label else "other_action") == group)
                for u, actions in raw_by_user.items()}
            name = group + "_count"
            process[name] = pd.Series(counts).reindex(process.index).fillna(0).astype(int)
            process[group + "_ratio"] = process[name].div(
                process.total_system_actions.replace(0, np.nan)).fillna(0)
            register(name, "process", "system_trace", "learning_action_label",
                     "count(mapped group=" + group + ")", "Số event thuộc nhóm " + group)
            register(group + "_ratio", "process", "system_trace", "learning_action_label",
                     name + " / total_system_actions", "Tỷ lệ event nhóm " + group,
                     "ratio", "[0,1]")
        for name, formula in [("total_system_actions", "count(all events)"),
                              ("action_diversity", "n_unique(nonmissing raw action labels)")]:
            register(name, "process", "system_trace", "learning_action_label", formula,
                     "Mức hoạt động / đa dạng action quan sát")

        # Các tỷ lệ process: mẫu số 0 -> 0 theo quy ước, không tạo inf.
        ratios = {
            "read_feedback_per_ask": ("read_feedback_count", "ask_chatbot_count"),
            "write_per_ask": ("write_count", "ask_chatbot_count"),
            "paste_per_ask": ("paste_count", "ask_chatbot_count"),
            "paste_per_write": ("paste_count", "write_count"),
            "rereading_per_reading": ("rereading_count", "reading_count"),
        }
        for name, (numer, denom) in ratios.items():
            process[name] = process[numer].div(process[denom].replace(0, np.nan)).fillna(0)
            register(name, "process_ratio", "system_trace", "learning_action_label",
                     numer + " / " + denom, "Tỷ lệ hành vi " + name,
                     "ratio", ">=0")

        # Index trên đĩa để thứ tự nhất quán xuyên cả 2 file và các sheet.
        db.execute("CREATE INDEX event_order ON events(user_id, ts, ordinal)")
        db.commit()
        bigrams = {
            ("ask_chatbot", "read_feedback"): "ask_to_feedback",
            ("read_feedback", "write"): "feedback_to_write",
            ("ask_chatbot", "paste"): "ask_to_paste",
            ("reading", "ask_chatbot"): "reading_to_ask",
            ("rereading", "ask_chatbot"): "rereading_to_ask",
            ("read_feedback", "ask_chatbot"): "feedback_to_ask",
            ("write", "ask_chatbot"): "write_to_ask",
            ("read_feedback", "reading"): "feedback_to_reading",
            ("reading", "write"): "reading_to_write",
        }
        trigrams = {
            ("ask_chatbot", "read_feedback", "write"): "ask_feedback_write",
            ("ask_chatbot", "read_feedback", "ask_chatbot"): "ask_feedback_ask",
            ("reading", "ask_chatbot", "read_feedback"): "reading_ask_feedback",
            ("ask_chatbot", "read_feedback", "paste"): "ask_feedback_paste",
        }
        seq_counts = defaultdict(Counter)
        seq_stats = defaultdict(Counter)
        gap_stats = defaultdict(Counter)
        last_user = last_ts = None
        recent = deque(maxlen=3)
        for user, ts, raw_label in db.execute(
                "SELECT user_id, ts, action FROM events ORDER BY user_id, ts, ordinal"):
            if user != last_user:
                last_user, last_ts = user, None
                recent.clear()
                seq_stats[user]["first_ts"] = ts
            seq_stats[user]["raw"] += 1
            if last_ts is not None:
                gap_stats[user]["sum_ms"] += ts - last_ts
                gap_stats[user]["n"] += 1
            last_ts = ts
            seq_stats[user]["last_ts"] = ts
            action = action_map.get(raw_label, "other_action")
            if recent and recent[-1] == action:
                continue
            seq_stats[user]["collapsed"] += 1
            recent.append(action)
            if len(recent) >= 2 and tuple(list(recent)[-2:]) in bigrams:
                seq_counts[user][bigrams[tuple(list(recent)[-2:])]] += 1
            if len(recent) == 3 and tuple(recent) in trigrams:
                seq_counts[user][trigrams[tuple(recent)]] += 1

        for user in process.index:
            st = seq_stats[user]
            process.loc[user, "raw_sequence_events"] = st["raw"]
            process.loc[user, "collapsed_sequence_events"] = st["collapsed"]
            process.loc[user, "sequence_reduction_pct"] = 100 * safe_div(
                st["raw"] - st["collapsed"], st["raw"])
            process.loc[user, "task_duration_minutes"] = (
                (st["last_ts"] - st["first_ts"]) / 60000 if st["raw"] else np.nan)
            process.loc[user, "avg_event_gap_seconds"] = (
                gap_stats[user]["sum_ms"] / gap_stats[user]["n"] / 1000
                if gap_stats[user]["n"] else np.nan)
            for pattern in list(bigrams.values()) + list(trigrams.values()):
                process.loc[user, pattern + "_count"] = seq_counts[user][pattern]
        print("Trace rows:", rows_seen, "| missing/invalid timestamps:", bad_timestamps,
              "| missing action:", missing_action, "| out-of-order adjacent events in source sheets:", out_of_order)
        print("Sequence raw / collapsed:", int(process.raw_sequence_events.sum()),
              "/", int(process.collapsed_sequence_events.sum()))
# Tại đây SQLite connection đã đóng và thư mục tạm đã được dọn.
for name, formula in [
    ("raw_sequence_events", "count(events with valid timestamp and action)"),
    ("collapsed_sequence_events", "count(consecutive distinct mapped actions)"),
    ("sequence_reduction_pct", "100 * (raw - collapsed) / raw"),
    ("task_duration_minutes", "(last timestamp - first timestamp) / 60000"),
    ("avg_event_gap_seconds", "mean(adjacent sorted timestamp gaps) / 1000")]:
    register(name, "activity_time" if "time" in name or "gap" in name or "duration" in name
             else "sequence", "system_trace", "log_trace_time; learning_action_label",
             formula, "Thống kê từ thứ tự event; duration gồm cả thời gian ngừng hoạt động",
             "numeric", ">=0", "NaN if insufficient valid timestamps")
display(process[["total_system_actions", "action_diversity",
                 "raw_sequence_events", "collapsed_sequence_events",
                 "task_duration_minutes"]].describe())
print("Validation: event được sort theo user_id, timestamp, thứ tự gốc; duration là khoảng quan sát, không phải thời gian học chủ động.")
""")
M("## 4.6 Raw count skewness audit")
C("""
raw_count_names = [c for c in process if c.endswith("_count") or c in
                   ["total_system_actions", "action_diversity", "raw_sequence_events",
                    "collapsed_sequence_events"]]
skew_table = pd.DataFrame({
    "feature_name": raw_count_names,
    "skewness": [process[c].skew() for c in raw_count_names],
})
skew_table["abs_skew"] = skew_table.skewness.abs()
display(skew_table.sort_values("abs_skew", ascending=False))
# Chỉ log1p raw process counts lệch mạnh; không log các tỷ lệ hoặc sequence counts.
log_names = [c for c in raw_count_names if c in
             ["total_system_actions", "ask_chatbot_count", "read_feedback_count",
              "reading_count", "rereading_count", "write_count", "paste_count",
              "off_task_count", "annotation_action_count", "navigation_count"]
             and abs(process[c].skew()) > 1]
for name in log_names:
    new = "log1p_" + name
    process[new] = np.log1p(process[name])
    register(new, "process_log", "system_trace", "learning_action_label",
             "log1p(" + name + ")", "Biến đổi log của count lệch mạnh",
             "numeric", ">=0", notes="Chọn khi |skew| > 1; giữ cả raw count.")
print("Chọn log1p khi |skew| > 1:", log_names)
print("Validation: giữ count gốc và chỉ thêm log cho nhóm count đủ lệch.")
""")
M("## 4.7–4.9 Sequence preprocessing, bigram and trigram features")
C("""
# Counts được tính sau khi sort và collapse trong cell streaming phía trên.
for pattern, stem in bigrams.items():
    count_name = stem + "_count"
    ratio_name = stem + "_ratio"
    denom = pattern[0] + "_count"
    process[ratio_name] = process[count_name].div(process[denom].replace(0, np.nan)).fillna(0)
    register(count_name, "sequence", "system_trace", "learning_action_label",
             "count(collapsed " + " -> ".join(pattern) + ")", "Số chuyển tiếp 2 bước")
    register(ratio_name, "sequence", "system_trace", "learning_action_label",
             count_name + " / " + denom, "Số chuyển tiếp trên số action xuất phát",
             "ratio", ">=0", notes="Mẫu số đếm raw action; proxy hành vi.")
for pattern, stem in trigrams.items():
    count_name = stem + "_count"
    ratio_name = stem + "_ratio"
    denom = pattern[0] + "_count"
    process[ratio_name] = process[count_name].div(process[denom].replace(0, np.nan)).fillna(0)
    register(count_name, "sequence", "system_trace", "learning_action_label",
             "count(collapsed " + " -> ".join(pattern) + ")", "Số chuỗi 3 bước")
    register(ratio_name, "sequence", "system_trace", "learning_action_label",
             count_name + " / " + denom, "Số chuỗi 3 bước trên số action xuất phát",
             "ratio", ">=0", notes="Mẫu số đếm raw action; proxy hành vi.")
sequence_frequency = pd.DataFrame([{
    "sequence": stem,
    "frequency": int(process[stem + "_count"].sum()),
    "users": int((process[stem + "_count"] > 0).sum()),
    "user_pct": round(100 * (process[stem + "_count"] > 0).mean(), 2),
    "sparse_flag": (process[stem + "_count"] > 0).mean() < .05,
} for stem in trigrams.values()])
display(sequence_frequency)
print("Validation: 4 trigram có chủ đích; sparse khi xuất hiện ở <5% sinh viên, vẫn giữ để review.")
""")
M("## 4.10 Annotation features")
C("""
ann = pd.read_excel(RAW / FILES["annotation"], usecols=["user_id", "default_tag"])
ann["user_id"] = ann.user_id.map(uid)
assert set(ann.user_id.dropna()) <= id_set
ann_counts = ann.groupby("user_id").size()
annotation = base_ids.copy().set_index("user_id")
annotation["annotation_count"] = ann_counts.reindex(annotation.index).fillna(0).astype(int)
annotation["used_annotation"] = annotation.annotation_count.gt(0).astype(int)
register("annotation_count", "annotation", "annotation_log", "user_id",
         "count(annotation rows)", "Số annotation")
register("used_annotation", "annotation", "annotation_log", "user_id",
         "1 if annotation_count > 0 else 0", "Có dùng annotation", "binary", "{0,1}")
print("Annotation users:", annotation.used_annotation.sum(),
      "| no annotation:", int((annotation.annotation_count == 0).sum()))
print("Tag distribution (audit; không dùng type vì độ tin cậy/ngữ nghĩa cần review):")
display(ann.default_tag.value_counts(dropna=False).head(12).to_frame("rows"))
print("Validation: sinh viên không có annotation được gán count=0, used_annotation=0.")
""")
M("## 4.11 Pre-task control variables")
C("""
def latest_response(filename, selected):
    frame = pd.read_excel(RAW / filename, usecols=["user_id", "response_time"] + selected)
    frame["user_id"] = frame.user_id.map(uid)
    assert set(frame.user_id.dropna()) <= id_set
    frame["_time"] = pd.to_datetime(frame.response_time, errors="coerce", dayfirst=True)
    print(filename, "| missing response_time:", frame._time.isna().sum(),
          "| duplicate user IDs:", frame.user_id.duplicated().sum())
    return (frame.dropna(subset=["user_id"]).sort_values("_time", kind="stable")
            .drop_duplicates("user_id", keep="last")
            .drop(columns=["response_time", "_time"]))

bio_cols = ["degree_level", "major"]
prior_cols = ["has_prior_knowledge_in_DS", "years_of_experience",
              "has_prior_knowledge_in_genai", "extent_of_familiar_genai"]
bio = latest_response(FILES["bio"], bio_cols)
prior = latest_response(FILES["prior"], prior_cols)
features_controls = base_ids.merge(bio, on="user_id", how="left").merge(prior, on="user_id", how="left")
assert features_controls.user_id.is_unique
for col in bio_cols:
    register(col, "control", "pre_task_biographic", col, "latest response by response_time",
             "Biến nền học thuật trước task", "categorical", "observed categories",
             "retain missing; encode within CV", "controls")
for col in prior_cols:
    register(col, "control", "pre_task_prior", col, "latest response by response_time",
             "Kiến thức/kinh nghiệm trước task", "categorical" if col == "extent_of_familiar_genai" else "numeric",
             "observed values", "retain missing; impute within CV", "controls")
display(features_controls.isna().sum().to_frame("missing"))
print("Validation: controls tách riêng, giữ missing và category gốc; không dùng post-task survey.")
""")
M("## Leakage Audit")
C("""
excluded = pd.DataFrame([
    ("proposal_score", "Target; chỉ gắn vào CSV đầu ra, loại khỏi predictor matrix"),
    ("final_proposal", "Văn bản kết quả cuối, phản ánh trực tiếp outcome"),
    ("5.7_post-experience_using_platform_survey.xlsx", "Post-task; có thể phản ánh kết quả sau trải nghiệm"),
    ("chatbot_utterance_text", "Raw response text; không cần cho baseline định nghĩa ở đây"),
    ("highlight_text; notes_text", "Raw annotation text; chưa đánh giá nguy cơ chứa nội dung kết quả"),
    ("response_time (surveys)", "Chỉ dùng chọn phản hồi cuối, không dùng predictor"),
], columns=["excluded_column_or_source", "reason"])
display(excluded)
# Tránh vô tình đưa cột kết quả hoặc văn bản proposal vào ba bộ feature.
for frame in [base, process, annotation, features_controls]:
    assert not (set(frame.columns) & {"proposal_score", "final_proposal"})
suspect = [c for c in list(base) + list(process) + list(annotation)
           if any(term in c.lower() for term in ["score", "proposal_text", "rubric", "post_task"])]
print("Potential leakage names for review:", suspect)
assert not suspect
print("Validation: predictor không chứa target, final_proposal, rubric hoặc post-task variables.")
""")
M("## 4.13 Build final feature sets")
C("""
features_baseline = base.merge(proposal[["user_id", "proposal_score"]],
                               on="user_id", how="left", validate="one_to_one")
features_improved = (base.merge(process.reset_index(), on="user_id", how="left", validate="one_to_one")
    .merge(annotation.reset_index(), on="user_id", how="left", validate="one_to_one")
    .merge(proposal[["user_id", "proposal_score"]], on="user_id", how="left", validate="one_to_one"))
for name, frame in [("baseline", features_baseline), ("improved", features_improved)]:
    assert len(frame) == 275 and frame.user_id.is_unique and set(frame.user_id) == id_set
    assert frame.proposal_score.equals(features_baseline.proposal_score)
    print(name, "shape:", frame.shape, "| missing target:", frame.proposal_score.isna().sum())
print("Validation: baseline và improved cùng 275 ID, cùng target; proposal_score không nằm trong feature dictionary predictor.")
""")
M("## 4.14 Feature quality control")
C("""
def quality(frame, dataset):
    rows = []
    predictors = frame.drop(columns=["user_id", "proposal_score"])
    for col in predictors:
        x = predictors[col]
        numeric = pd.to_numeric(x, errors="coerce") if pd.api.types.is_numeric_dtype(x) else None
        unique = x.nunique(dropna=True)
        mode_pct = x.value_counts(normalize=True, dropna=False).iloc[0] * 100 if len(x) else np.nan
        zero_pct = 100 * x.eq(0).mean() if numeric is not None else np.nan
        rows.append(dict(dataset=dataset, feature_name=col,
            missing_count=int(x.isna().sum()), missing_pct=100 * x.isna().mean(),
            n_unique=int(unique), zero_pct=zero_pct,
            skewness=numeric.skew() if numeric is not None else np.nan,
            constant_flag=unique <= 1,
            near_constant_flag=mode_pct >= 95,
            sparse_flag=zero_pct >= 95 if numeric is not None else False,
            extreme_skew_flag=abs(numeric.skew()) > 5 if numeric is not None else False))
    return pd.DataFrame(rows)
feature_quality_report = pd.concat([
    quality(features_baseline, "baseline"), quality(features_improved, "improved")
], ignore_index=True)
for name, frame in [("baseline", features_baseline), ("improved", features_improved)]:
    numeric = frame.select_dtypes(include="number")
    assert not np.isinf(numeric.to_numpy(dtype=float)).any()
    print(name, "duplicate IDs:", frame.user_id.duplicated().sum(),
          "| missing cells:", frame.isna().sum().sum(),
          "| constant:", feature_quality_report.query("dataset == @name").constant_flag.sum(),
          "| sparse:", feature_quality_report.query("dataset == @name").sparse_flag.sum())
display(feature_quality_report.sort_values(
    ["dataset", "sparse_flag", "missing_pct"], ascending=[True, False, False]).head(20))
print("Validation: báo cáo flag, không tự loại feature sparse, constant, skewed hoặc outlier score.")
""")
M("## 4.15 Feature space size audit")
C("""
n_baseline = len(features_baseline.columns) - 2
n_improved = len(features_improved.columns) - 2
group_counts = pd.DataFrame({
    "metric": ["n_samples", "n_baseline_features", "n_process_features",
               "n_sequence_features", "n_annotation_features", "n_control_features",
               "n_improved_features", "feature_sample_ratio"],
    "value": [275, n_baseline,
              sum(x["feature_group"] in ["process", "process_ratio", "process_log", "activity_time"]
                  for x in dictionary),
              sum(x["feature_group"] == "sequence" for x in dictionary),
              len(annotation.columns), len(features_controls.columns) - 1,
              n_improved, n_improved / 275],
})
display(group_counts)
if n_improved / 275 > .2:
    print("Warning: nhiều feature so với 275 sinh viên; Phase ML cần chọn/regularize trong CV.")
print("Validation: chỉ audit kích thước, không giảm chiều toàn dataset.")
""")
M("## 4.16 Feature dictionary")
C("""
feature_dictionary = pd.DataFrame(dictionary)
all_predictors = set(features_improved.columns) - {"user_id", "proposal_score"}
all_predictors |= set(features_controls.columns) - {"user_id"}
assert set(feature_dictionary.feature_name) == all_predictors
assert feature_dictionary.feature_name.is_unique
display(feature_dictionary.head(12))
print("Dictionary rows:", len(feature_dictionary), "| predictor columns:", len(all_predictors))
print("Validation: mỗi predictor có đúng một dòng metadata.")
""")
M("## 4.17 Save outputs")
C("""
paths = {
    "baseline": OUT / "features_baseline.csv",
    "improved": OUT / "features_improved.csv",
    "controls": OUT / "features_controls.csv",
    "dictionary": OUT / "feature_dictionary.csv",
    "quality": OUT / "feature_quality_report.csv",
}
for key, frame in [("baseline", features_baseline), ("improved", features_improved),
                   ("controls", features_controls), ("dictionary", feature_dictionary),
                   ("quality", feature_quality_report)]:
    frame.to_csv(paths[key], index=False, encoding="utf-8-sig")
    print(key, paths[key], frame.shape)
print("Validation: chỉ ghi outputs, không ghi data/raw.")
""")
M("## 4.18 Validation after save")
C("""
saved = {key: pd.read_csv(path, dtype={"user_id": "string"} if key in
                          ["baseline", "improved", "controls"] else None)
         for key, path in paths.items()}
for key in ["baseline", "improved"]:
    frame = saved[key]
    assert frame.shape == (275, len(features_baseline.columns) if key == "baseline"
                          else len(features_improved.columns))
    assert frame.user_id.is_unique and set(frame.user_id) == id_set
    assert "proposal_score" in frame and "final_proposal" not in frame
    assert frame.proposal_score.equals(saved["baseline"].proposal_score)
    assert list(frame.columns) == list(features_baseline.columns if key == "baseline"
                                     else features_improved.columns)
assert saved["controls"].user_id.is_unique and set(saved["controls"].user_id) == id_set
assert set(saved["dictionary"].feature_name) == all_predictors
display(pd.DataFrame([dict(file=k, rows=len(v), columns=len(v.columns),
    missing_cells=int(v.isna().sum().sum()),
    duplicate_user_id=int(v.user_id.duplicated().sum()) if "user_id" in v else np.nan)
    for k, v in saved.items()]))
print("Validation: CSV đọc lại đúng shape, ID, target và tên cột.")
""")
M("# Phase 4 Summary")
C("""
sparse_features = feature_quality_report.loc[
    (feature_quality_report.dataset == "improved") & feature_quality_report.sparse_flag,
    "feature_name"].tolist()
summary_text = (
    "1. Baseline: volume, độ dài, intent, response code và thời gian dialogue.\\n"
    "2. Improved bổ sung process counts/ratios, timing, sequence và annotation.\\n"
    f"3. Baseline features: {n_baseline}.\\n"
    f"4. Improved features: {n_improved}.\\n"
    f"5. Sequence features: {sum(x['feature_group'] == 'sequence' for x in dictionary)}.\\n"
    f"6. Process groups: {', '.join(groups)}.\\n"
    f"7. log1p: {', '.join(log_names) if log_names else 'none'}.\\n"
    f"8. Sparse flags: {', '.join(sparse_features) if sparse_features else 'none'}.\\n"
    "9. Leakage: final_proposal, post-task survey, rubric/outcome fields excluded; "
    "proposal_score chỉ là target.\\n"
    "10. Hạn chế: proxy hành vi, thời gian ngừng hoạt động, nhãn gộp, sequence hiếm "
    "và tỷ lệ feature/sample cao."
)
print(summary_text)
""")
M("""
## Notes for Research Report

### Research decision
Baseline chỉ dùng tương tác/prompt với GenAI để đo mức thông tin tối thiểu. Target proposal_score chỉ dùng để đánh giá sau này.

### Improvement rationale
Improved thêm hành vi đọc, viết, feedback, annotation và thứ tự action nhằm kiểm tra giá trị bổ sung của quá trình học.

### Data processing decisions
System log được đọc từng dòng và đưa ID, timestamp, action vào SQLite tạm để sort xuyên file/sheet. Các action giống nhau liên tiếp được collapse trước khi đếm transition. Timestamp mili giây Unix được parse; event thiếu timestamp vẫn tính process count nhưng không tham gia sequence. Mẫu số bằng 0 cho ratio được quy ước thành 0; giá trị timing thiếu được giữ NaN. Không tạo active duration vì chưa có ngưỡng inactivity có cơ sở.

### Leakage prevention
Loại final_proposal, rubric/score kết quả, post-task survey và raw text có thể chứa kết quả. proposal_score chỉ là target; controls pre-task tách riêng. Việc impute/encode được để trong từng fold của Phase ML.

### Behavioral interpretation
Duration, count và transition là proxy từ telemetry, không phải bằng chứng trực tiếp về suy nghĩ, phản tư hoặc quan hệ nhân quả.

### Sample-size limitation
Khoảng 275 sinh viên, nên mô hình với nhiều feature có nguy cơ overfit. Phase ML cần chọn/regularize bên trong cross-validation.

### Outputs
outputs/features_baseline.csv, outputs/features_improved.csv, outputs/features_controls.csv, outputs/feature_dictionary.csv và outputs/feature_quality_report.csv.
""")

nb.cells = cells
nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
               "language_info": {"name": "python"}}
# openpyxl Workbook cần đóng rõ ràng sau khi đọc read_only.
for cell in nb.cells:
    if cell.cell_type == "code":
        cell.source = cell.source.replace(
            "with load_workbook(RAW / filename, read_only=True, data_only=True) as wb:",
            "with closing(load_workbook(RAW / filename, read_only=True, data_only=True)) as wb:")
target = Path(__file__).with_name("04_feature_engineering.ipynb")
nbf.write(nb, target)
print("Wrote", target, "cells:", len(nb.cells))
