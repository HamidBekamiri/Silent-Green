"""Build the public label release (label columns only; no WRDS/Compustat/CRSP fields).
Args: label_csv out_dir"""
import sys, os, pandas as pd, numpy as np
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
cols = ["patent_id","filing_date","filing_year","appYear","p_green","candidate_group","A","M",
        "llm_gold_green_Qwen","confidence_Qwen","domain_Qwen","benefit_type_Qwen","reason_Qwen","L_Qwen",
        "llm_gold_green_Gemma","confidence_Gemma","domain_Gemma","benefit_type_Gemma","reason_Gemma","L_Gemma",
        "L_consensus","unresolved","false_green","silent_green","corrected_green",
        "llm_model_Qwen","llm_model_Gemma","prompt_version_Qwen","input_prompt_hash_Qwen","input_prompt_hash_Gemma"]
d = pd.read_csv(src, usecols=cols, dtype=str, low_memory=False)
def b(x): return x.map({"True":1,"False":0,"1":1,"0":0,"1.0":1,"0.0":0}).astype("Int8")
fy = pd.to_numeric(d.filing_year, errors="coerce")
fy = fy.fillna(pd.to_datetime(d.filing_date, errors="coerce").dt.year)
r = pd.DataFrame({
 "patent_id": d.patent_id,
 "filing_date": d.filing_date,
 "filing_year": fy.astype("Int16"),
 "y02_admin": b(d.A),
 "tf_p_green": pd.to_numeric(d.p_green, errors="coerce").round(5),
 "tf_green_088": b(d.M),
 "disagreement_pool": d.candidate_group,
})
for j in ["Qwen","Gemma"]:
    k = j.lower()
    r[f"{k}_green"] = pd.to_numeric(d[f"llm_gold_green_{j}"], errors="coerce").astype("Int8")
    r[f"{k}_benefit_type"] = d[f"benefit_type_{j}"]
    r[f"{k}_mechanism_label"] = pd.to_numeric(d[f"L_{j}"], errors="coerce").astype("Int8")
    r[f"{k}_confidence"] = d[f"confidence_{j}"]
    r[f"{k}_domain"] = d[f"domain_{j}"]
    r[f"{k}_reason"] = d[f"reason_{j}"]
r["consensus_label"] = pd.to_numeric(d.L_consensus, errors="coerce").astype("Int8")
r["unresolved"] = b(d.unresolved)
r["false_green"] = b(d.false_green)
r["silent_green"] = b(d.silent_green)
r["corrected_green"] = b(d.corrected_green)
r["qwen_model"] = d.llm_model_Qwen; r["gemma_model"] = d.llm_model_Gemma
r["prompt_version"] = d.prompt_version_Qwen
r["qwen_prompt_md5"] = d.input_prompt_hash_Qwen; r["gemma_prompt_md5"] = d.input_prompt_hash_Gemma
print("rows", len(r), "unique ids", r.patent_id.nunique())
print("Y02", int(r.y02_admin.sum()), "TF", int(r.tf_green_088.sum()), "FG", int(r.false_green.sum()),
      "SG", int(r.silent_green.sum()), "unres", int(r.unresolved.sum()), "corrected", int(r.corrected_green.sum()))
print("filing_year missing", int(r.filing_year.isna().sum()))
print(r.disagreement_pool.value_counts(dropna=False).to_dict())
print("benefit Qwen", r.qwen_benefit_type.value_counts(dropna=False).to_dict())
print("check corrected = Y02 - FG + SG on file:", int(((r.y02_admin==1)&(r.false_green==0)).sum() + r.silent_green.sum()))
r.to_parquet(os.path.join(out, "y02_labels_admin_tf_llm.parquet"), index=False, compression="zstd")
r.to_csv(os.path.join(out, "y02_labels_admin_tf_llm.csv.gz"), index=False, compression="gzip")
for f in os.listdir(out): print(f, round(os.path.getsize(os.path.join(out,f))/1e6,1), "MB")
