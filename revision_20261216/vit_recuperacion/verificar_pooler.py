#!/usr/bin/env python3
"""Diagnóstico algebraico de candidatos de pooler. Sin imágenes, test ni forward."""
import os
os.environ["CUDA_VISIBLE_DEVICES"]=""
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
os.environ["OMP_NUM_THREADS"]="2"
os.environ["OPENBLAS_NUM_THREADS"]="2"
os.environ["MKL_NUM_THREADS"]="2"
import gc
import hashlib
import json
from pathlib import Path
import random
import numpy as np
import torch
from transformers import AutoImageProcessor, AutoModel

ROOT=Path(__file__).resolve().parents[2]
SNAP=Path.home()/".cache/huggingface/hub/models--google--vit-base-patch16-224/snapshots/3f49326eb077187dfe1c2a2bb15fbd74e6ab91e3"
torch.set_num_threads(2)
def digest(t):
    return hashlib.sha256(t.detach().cpu().contiguous().numpy().tobytes()).hexdigest()
def candidate(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    # Mismo orden general del productor legado: procesador y luego modelo.
    AutoImageProcessor.from_pretrained(str(SNAP),local_files_only=True)
    model,info=AutoModel.from_pretrained(str(SNAP),local_files_only=True,output_loading_info=True)
    w=model.pooler.dense.weight.detach().clone()
    b=model.pooler.dense.bias.detach().clone()
    gamma=model.layernorm.weight.detach().clone()
    beta=model.layernorm.bias.detach().clone()
    missing=sorted(info.get("missing_keys",[]))
    hashes={"weight":digest(w),"bias":digest(b),"rng_after":digest(torch.get_rng_state())}
    del model
    gc.collect()
    return tuple(t.numpy().astype(np.float64) for t in (w,b,gamma,beta)),hashes,missing
def residual(y,params):
    w,b,gamma,beta=params
    valid=np.isfinite(y).all(axis=1)&(np.abs(y)<1).all(axis=1)
    y=y[valid]
    if not len(y):
        return {"valid":0}
    x=np.linalg.solve(w,(np.arctanh(y)-b).T).T
    z=(x-beta)/gamma
    return {"valid":len(y),"mean_abs_median":float(np.median(np.abs(z.mean(axis=1)))),
            "variance_minus_one_abs_median":float(np.median(np.abs(z.var(axis=1)-1))),
            "max_abs_mean":float(np.max(np.abs(z.mean(axis=1))))}
def main():
    manifest=ROOT/"results/analysis/consultas_joaquin_20261114_v1/canonical_panel_calls_94.csv"
    import csv
    with manifest.open() as f:
        entries={(r["dataset"],r["outer_fold"]):r for r in csv.DictReader(f)
                 if r["dataset"] in ("CUReT","SoilOriginal") and r["classifier"]=="svm"
                 and r["seed"]=="42" and r["outer_fold"] in ("0","1","4")}
    samples={}
    for name,base in [("CUReT","embeddings_confirmatory/CUReT"),("SoilOriginal","embeddings_extensions/SoilOriginal")]:
        arr=np.load(ROOT/base/"vit_b16.npy",mmap_mode="r")
        if name=="CUReT":
            status=json.loads((ROOT/entries[(name,"0")]["status_json"]).read_text())
            train=set(range(len(arr)))-set(status["rows"])
            excluded=set(status["rows"])
        else:
            trains=[]
            excluded=set()
            for fold in ("1","4"):
                q=(ROOT/entries[(name,fold)]["calls_csv"]).parent.parent/"quality/status.json"
                status=json.loads(q.read_text())
                trains.append(set(status["training_indices"]))
                excluded.update(status["external_indices"])
            train=set.intersection(*trains)
        indices=sorted(train)[:32]
        assert len(indices)==32 and not set(indices)&excluded
        samples[name]=np.asarray(arr[indices],dtype=np.float64)
    out=[]
    first=None
    for seed in (42,42,43):
        params,h,missing=candidate(seed)
        if first is None:
            first=h.copy()
        # Control sintético algebraico, sin pasar imágenes por el modelo.
        rng=np.random.default_rng(111)
        z=rng.normal(size=(3,768))
        z=(z-z.mean(axis=1,keepdims=True))/z.std(axis=1,keepdims=True)
        w,b,gamma,beta=params
        y=np.tanh((z*gamma+beta)@w.T+b)
        synthetic=residual(y,params)
        assert synthetic["mean_abs_median"]<1e-8
        out.append({"seed":seed,"fingerprints":h,"matches_first":h==first,
                    "missing_keys":missing,"synthetic":synthetic,
                    "archived_training_only":{k:residual(v,params) for k,v in samples.items()}})
        del params
    print(json.dumps(out,indent=2))
if __name__=="__main__":
    main()
