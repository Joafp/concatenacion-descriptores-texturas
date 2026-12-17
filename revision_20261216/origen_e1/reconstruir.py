#!/usr/bin/env python3
"""Reconstrucción de puntuaciones E1 desde cabezas y cachés archivados. Sin fit."""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[k]="2"
os.environ["CUDA_VISIBLE_DEVICES"]=""
import gzip
import hashlib
import json
from pathlib import Path
import joblib
import numpy as np
from threadpoolctl import threadpool_limits

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
PREP=ROOT/"results/analysis/top4_online_latency_preparation_20261115_v1/manifest.json"
def read(p):
    return json.loads(p.read_text())
def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()
def l2(x):
    x=np.asarray(x,dtype=np.float32)
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-12)
def main():
    proto=read(ROOT/"results/exploratory/topk_cascade/top4_fixed_kth_completion_20261115_v1/protocol_frozen.json")
    conditions={c["id"]:c for c in proto["conditions"]}
    report={}
    with threadpool_limits(limits=2):
        for case in read(PREP)["cases"]:
            cid=case["id"]
            c=conditions[cid]
            src={Path(p).name:ROOT/p for p in case["sources"] if p.endswith(("/models.joblib","/scores_predictions.json.gz","/selection_pretest.json"))}
            assert len(src)==3
            for p in src.values():
                rel=p.relative_to(ROOT).as_posix()
                assert sha(p)==case["sources"][rel],rel
            with gzip.open(src["scores_predictions.json.gz"],"rt") as f:
                archived=json.load(f)
            assert archived["test_indices"]==c["test_indices"]
            test=np.asarray(c["test_indices"],dtype=int)
            models=joblib.load(src["models.joblib"])
            chosen=read(src["selection_pretest.json"])["selected"]["selected"]
            blocks=c["top4_blocks"]
            cache={}
            for b in set(blocks)|set(c["cheap_candidates"]):
                x=np.load(ROOT/c["embedding_directory"]/(b+".npy"),allow_pickle=False)
                cache[b]=l2(x)[test]
            stats={}
            preds={}
            scores={}
            for name,model in models.items():
                members=blocks if name=="top4_direct" else [name]
                x=np.concatenate([cache[b] for b in members],axis=1)
                score=np.asarray(model.decision_function(x),dtype=float)
                if score.ndim==1:
                    score=np.column_stack([-score/2,score/2])
                assert list(model.classes_)==archived["class_order"]
                ref=np.asarray(archived["test_scores"][name],dtype=float)
                assert score.shape==ref.shape
                pred=model.classes_[np.argmax(score,axis=1)]
                stats[name]={"score_elements":int(score.size),"exact_elements":int((score==ref).sum()),
                             "max_abs_difference":float(np.max(np.abs(score-ref))),
                             "prediction_differences":int(np.sum(pred!=archived["predictions"][name]))}
                preds[name]=pred
                scores[name]=score
            if chosen["route"]=="topk_direct":
                mask=np.ones(len(test),dtype=bool)
                pred=preds["top4_direct"]
            else:
                base=chosen["cheap"]
                ordered=np.sort(scores[base],axis=1)
                mask=ordered[:,-1]-ordered[:,-2]<=chosen["threshold"]
                pred=np.where(mask,preds["top4_direct"],preds[base])
            stats["cascade"]={"mask_differences":int(np.sum(mask!=archived["request_masks"]["selected_cascade"])),
                              "prediction_differences":int(np.sum(pred!=archived["predictions"]["selected_cascade"]))}
            report[cid]=stats
    heads=[v for case in report.values() for k,v in case.items() if k!="cascade"]
    total={"conditions":len(report),"heads":len(heads),
           "score_elements":sum(v["score_elements"] for v in heads),
           "exact_elements":sum(v["exact_elements"] for v in heads),
           "max_abs_difference":max(v["max_abs_difference"] for v in heads),
           "head_prediction_differences":sum(v["prediction_differences"] for v in heads),
           "cascade_mask_differences":sum(c["cascade"]["mask_differences"] for c in report.values()),
           "cascade_prediction_differences":sum(c["cascade"]["prediction_differences"] for c in report.values())}
    (HERE/"diagnostico.json").write_text(json.dumps({"summary":total,"cases":report},indent=2)+"\n")
    print(json.dumps(total,indent=2))
if __name__=="__main__":
    main()
