"""Build the 700-case full-text review release and recode pool names in the label release.
Args: private_key merged_with_chatgpt claude_jsonl_dir chatgpt_jsonl_dir label_release_dir"""
import sys, os, glob, json, pandas as pd
key, merged, cdir, gdir, rel = sys.argv[1:6]
POOL = {"candidate_type_I_greenwashing": "Y02_only", "candidate_type_II_silent_green": "TF_only"}
STRAT = {"10_cons0":"Y02_only, consensus not green (False Green)", "10_cons1":"Y02_only, consensus green",
         "10_unres":"Y02_only, unresolved", "01_cons1":"TF_only, consensus green (Silent Green)",
         "01_cons0":"TF_only, consensus not green", "01_unres":"TF_only, unresolved",
         "11_none":"Y02 and TF both green", "00_none":"Y02 and TF both not green"}
# recode pool names in the full label release
lp = os.path.join(rel, "y02_labels_admin_tf_llm.parquet")
L = pd.read_parquet(lp)
L["disagreement_pool"] = L.disagreement_pool.map(POOL).fillna("both_green")
L.to_parquet(lp, index=False, compression="zstd")
L.to_csv(os.path.join(rel, "y02_labels_admin_tf_llm.csv.gz"), index=False, compression="gzip")
print("pool:", L.disagreement_pool.value_counts().to_dict())

k = pd.read_csv(key, dtype={"patent_id": str})[["case_id", "patent_id"]]
m = pd.read_csv(merged)
def load(dirn, tag):
    rows = [json.loads(l) for f in sorted(glob.glob(os.path.join(dirn, "batch_*.jsonl"))) for l in open(f) if l.strip()]
    df = pd.DataFrame(rows)[["case_id","env_scope","green_label","confidence","domain","basis","evidence_quote","reason"]]
    return df.rename(columns={c: f"{tag}_{c}" for c in df.columns if c != "case_id"})
c = load(cdir, "claude"); g = load(gdir, "chatgpt")
out = k.merge(m[["case_id","stratum","w","A","M","L_Qwen","L_Gemma","L_consensus","unresolved","corrected","p_green"]], on="case_id", how="left")
out = out.merge(c, on="case_id", how="left").merge(g, on="case_id", how="left")
def three(s, tag):
    s = s.fillna("missing")
    out[f"{tag}_narrow"] = s.map(lambda v: pd.NA if v in ("U","missing") else int(v == "climate")).astype("Int8")
    out[f"{tag}_core"] = s.map(lambda v: pd.NA if v in ("U","missing") else int(v in ("climate","env_in_scope"))).astype("Int8")
    out[f"{tag}_broad"] = s.map(lambda v: pd.NA if v in ("U","missing") else int(v in ("climate","env_in_scope","env_other"))).astype("Int8")
three(out.claude_env_scope, "claude"); three(out.chatgpt_env_scope, "chatgpt")
out.insert(2, "sample_stratum", out.stratum.map(STRAT)); out = out.drop(columns="stratum")
out = out.rename(columns={"w":"population_weight","A":"y02_admin","M":"tf_green_088","p_green":"tf_p_green",
                          "L_Qwen":"qwen_mechanism_label","L_Gemma":"gemma_mechanism_label","L_consensus":"consensus_label",
                          "corrected":"corrected_green"})
out["fulltext_available"] = out.claude_env_scope.notna().astype(int)
out["google_patents_url"] = "https://patents.google.com/patent/US" + out.patent_id.astype(str)
first = ["case_id","patent_id","sample_stratum","population_weight","y02_admin","tf_p_green","tf_green_088",
         "qwen_mechanism_label","gemma_mechanism_label","consensus_label","unresolved","corrected_green","fulltext_available",
         "claude_env_scope","claude_narrow","claude_core","claude_broad","chatgpt_env_scope","chatgpt_narrow","chatgpt_core","chatgpt_broad"]
out = out[first + [c for c in out.columns if c not in first]]
assert len(out) == 700 and out.patent_id.notna().all()
# consistency with the full label file
chk = out.merge(L[["patent_id","y02_admin","tf_green_088","consensus_label"]], on="patent_id", how="left", suffixes=("","_L"))
both = chk.y02_admin_L.notna()
print("in label file:", int(both.sum()), "Y02 match:", int((chk.y02_admin[both]==chk.y02_admin_L[both]).sum()),
      "TF match:", int((chk.tf_green_088[both]==chk.tf_green_088_L[both]).sum()))
out.to_csv(os.path.join(rel, "fulltext_review_700_claude_chatgpt.csv"), index=False)
print("700 file:", out.shape, "fulltext:", int(out.fulltext_available.sum()))
for f in sorted(os.listdir(rel)): print(f, round(os.path.getsize(os.path.join(rel,f))/1e6,2), "MB")
