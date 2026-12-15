#!/usr/bin/env python3
"""Probe the exact categorical class in an official sb3-contrib 2.7.1 wheel.
Requires an existing compatible torch/gym/SB3 environment, without replacing it.
Usage: venv/bin/python scripts/paper/probe_ppo_fallback_v2.py /path/sb3_contrib-2.7.1-py3-none-any.whl
Only the class is executed, to avoid Python/API mismatches elsewhere in the wheel.
"""
import hashlib,json,sys,zipfile
from pathlib import Path
import torch
R=Path(__file__).resolve().parents[2]
wheel=Path(sys.argv[1]);assert wheel.name=='sb3_contrib-2.7.1-py3-none-any.whl'
with zipfile.ZipFile(wheel) as z:source=z.read('sb3_contrib/common/maskable/distributions.py')
scope={};exec(source.decode().split('class MaskableDistribution(')[0],scope);cls=scope['MaskableCategorical'];rows=[]
for n in (100,196,529):
 old=cls(logits=torch.linspace(-3,3,n),masks=torch.zeros(n,dtype=torch.bool));new=cls(logits=torch.linspace(-5,8,n),masks=torch.zeros(n,dtype=torch.bool));i=torch.tensor(0)
 row=dict(n_actions=n,sampling_probability=old.probs[0].item(),stored_old_log_prob=old.log_prob(i).item(),new_log_prob=new.log_prob(i).item(),likelihood_ratio=torch.exp(new.log_prob(i)-old.log_prob(i)).item());assert row['likelihood_ratio']==1;rows.append(row)
data=dict(sb3_source_version='2.7.1, exact class in official wheel',wheel_sha256=hashlib.sha256(wheel.read_bytes()).hexdigest(),source_sha256=hashlib.sha256(source).hexdigest(),torch_execution_version=torch.__version__,note='Source audit plus bounded numeric probe, not reconstructed training. Uniform sampling need not yield stored log_prob=-log(n) due to float32 rounding.',results=rows)
p=R/'docs/AIO-mesh-rev1/evidence/version2_20261125/ppo_fallback_probe.json';p.write_text(json.dumps(data,indent=2)+'\n');print('All-false fallback ratios verified:',[r['likelihood_ratio'] for r in rows])
