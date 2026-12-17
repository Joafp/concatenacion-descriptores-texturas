#!/usr/bin/env python3
"""Compara formas de lote de decision_function sobre filas cacheadas, sin fit."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[k]="1"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import gzip,hashlib,json
from pathlib import Path
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
def read(p):
    return json.loads(p.read_text())
def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
def l2(x):
    x=np.asarray(x,dtype=np.float32)
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
def scores(model,x):
    a=np.asarray(model.decision_function(x),dtype=float)
    return np.column_stack([-a/2,a/2]) if a.ndim==1 else a
def main():
    prep=read(ROOT/"results/analysis/top4_online_latency_preparation_20261115_v1/manifest.json")
    protocol=read(ROOT/"results/exploratory/topk_cascade/top4_fixed_kth_completion_20261115_v1/protocol_frozen.json")
    cases={c["id"]:c for c in protocol["conditions"]}
    out={}
    with threadpool_limits(limits=1):
        for p in prep["cases"]:
            cid=p["id"]; c=cases[cid]
            sources={Path(n).name:ROOT/n for n in p["sources"] if n.endswith(("/models.joblib","/scores_predictions.json.gz","/selection_pretest.json"))}
            for n,path in sources.items():
                assert sha(path)==p["sources"][path.relative_to(ROOT).as_posix()]
            with gzip.open(sources["scores_predictions.json.gz"],"rt") as f: arc=json.load(f)
            models=joblib.load(sources["models.joblib"])
            positions=np.unique(np.linspace(0,len(c["test_indices"])-1,min(16,len(c["test_indices"])),dtype=int))
            idx=np.asarray(c["test_indices"])[positions]
            cache={b:l2(np.load(ROOT/c["embedding_directory"]/(b+".npy"),mmap_mode="r")[idx])
                   for b in set(c["top4_blocks"])|set(c["cheap_candidates"])}
            stats={}; row_scores={}
            for name,m in models.items():
                blocks=c["top4_blocks"] if name=="top4_direct" else [name]
                x=np.concatenate([cache[b] for b in blocks],axis=1)
                batch=scores(m,x)
                single=np.concatenate([scores(m,x[i:i+1]) for i in range(len(x))],axis=0)
                ref=np.asarray(arc["test_scores"][name],dtype=float)[positions]
                stats[name]={"elements":int(batch.size),"row_vs_batch_different":int(np.sum(single!=batch)),
                    "row_vs_batch_max_abs":float(np.max(np.abs(single-batch))),
                    "batch_vs_archive_max_abs":float(np.max(np.abs(batch-ref))),
                    "row_vs_archive_max_abs":float(np.max(np.abs(single-ref))),
                    "row_vs_batch_class_differences":int(np.sum(np.argmax(single,axis=1)!=np.argmax(batch,axis=1)))}
                row_scores[name]=single
            selected=read(sources["selection_pretest.json"])["selected"]["selected"]
            if selected["route"]=="topk_direct":
                mask=np.ones(len(idx),dtype=bool)
            else:
                ordered=np.sort(row_scores[selected["cheap"]],axis=1)
                mask=ordered[:,-1]-ordered[:,-2]<=selected["threshold"]
            stats["route"]={"samples":len(idx),"differences_vs_archive":int(np.sum(mask!=np.asarray(arc["request_masks"]["selected_cascade"])[positions]))}
            out[cid]=stats
    heads=[v for case in out.values() for k,v in case.items() if k!="route"]
    summary={"cases":len(out),"heads":len(heads),"score_elements":sum(h["elements"] for h in heads),
             "row_vs_batch_different":sum(h["row_vs_batch_different"] for h in heads),
             "row_vs_batch_max_abs":max(h["row_vs_batch_max_abs"] for h in heads),
             "batch_vs_archive_max_abs":max(h["batch_vs_archive_max_abs"] for h in heads),
             "row_vs_archive_max_abs":max(h["row_vs_archive_max_abs"] for h in heads),
             "class_differences":sum(h["row_vs_batch_class_differences"] for h in heads),
             "route_differences":sum(c["route"]["differences_vs_archive"] for c in out.values()),
             "scope":"Primeras y últimas posiciones y 14 intermedias equiespaciadas por condición; un hilo, sin fit ni RGB."}
    (HERE/"diagnostico.json").write_text(json.dumps({"summary":summary,"cases":out},indent=2)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__":
    main()
