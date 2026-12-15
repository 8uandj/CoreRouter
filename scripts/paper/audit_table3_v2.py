#!/usr/bin/env python3
"""Reproduce Table 3 by enumerating signed ranks; never rerun simulator/model."""
import csv, hashlib, json, math, random, re, statistics
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'docs/AIO-mesh-rev1/evidence/version2_20261125'
SOURCE=ROOT/'docs/AIO-mesh-rev1/evidence/model_refresh_20261120/stress_per_seed_all_topologies.csv'
TOPS=('vietnam','nsfnet','geant2'); SCENS=('elephant_stress','burst_surge','chaos')
NAMES={'vietnam':'Vietnam','nsfnet':'NSFNET','geant2':'GEANT2'}
PROFILES=dict(zip(SCENS,'EBC'))
def exact(deltas):
    nonzero=[d for d in deltas if d]
    if not nonzero:return dict(n_nonzero=0,tail_count=1,sign_assignments=1,raw_p=1.,rank_biserial=0.)
    absvals=sorted(set(map(abs,nonzero))); ranks={}; pos=1
    for val in absvals:
        n=sum(abs(d)==val for d in nonzero)
        ranks[val]=2*pos+n-1 # Twice average rank, exact integer.
        pos+=n
    rr=[ranks[abs(d)] for d in nonzero];total=sum(rr)
    observed=sum(r for r,d in zip(rr,nonzero) if d>0)
    sums=np.array([0],dtype=np.int64)
    for rank in rr:sums=np.concatenate((sums,sums+rank))
    assert len(sums)==2**len(nonzero)
    count=int(np.count_nonzero(np.abs(2*sums-total)>=abs(2*observed-total)))
    return dict(n_nonzero=len(nonzero),tail_count=count,sign_assignments=len(sums),raw_p=count/len(sums),rank_biserial=(2*observed-total)/total)
def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    OUT.mkdir(exist_ok=True,parents=True)
    rows=list(csv.DictReader(SOURCE.open()));allpairs=[];out=[];table2=[]
    paper=(ROOT/'docs/AIO-mesh-rev1/rev1.tex').read_text()
    block=paper.split('\\label{tab:simulation_acceptance_summary}',1)[1].split('\\end{table}',1)[0]
    for ti,t in enumerate(TOPS):
        segment=block.split('\\textit{'+NAMES[t]+'}',1)[1].split('\\multicolumn',1)[0]
        for pol,label in [('traditional_greedy','Greedy'),('decoupled_ai','DAI'),('saf_h','SAF-H'),('cspf','CSPF'),('harp','HARP')]:
            line=next(l for l in segment.splitlines() if l.startswith(label+' &'))
            nums=re.findall(r'[-+]?\d+\.\d+',line)
            assert len(nums)==6
            for si,sc in enumerate(SCENS):
                vals=[float(r['safe_acceptance_rate']) for r in rows if r['topology']==t and r['scenario']==sc and r['algorithm']==pol+'_protected']
                assert len(vals)==20
                mean,sd=statistics.mean(vals),statistics.stdev(vals)
                assert f'{mean:.2f}'==nums[2*si] and f'{sd:.2f}'==nums[2*si+1],(t,sc,pol)
                table2.append(dict(topology=t,scenario=sc,policy=pol,mean=mean,sample_sd=sd,table2_match=True))
        for si,sc in enumerate(SCENS):
            groups={a:{int(r['seed']):r for r in rows if r['topology']==t and r['scenario']==sc and r['algorithm']==a+'_protected'} for a in ('harp','saf_h','cspf')}
            seeds=sorted(groups['harp']);assert len(seeds)==20 and all(sorted(g)==seeds for g in groups.values())
            for bi,baseline in enumerate(('saf_h','cspf')):
                ds=[]
                for seed in seeds:
                    a,b=groups['harp'][seed],groups[baseline][seed]
                    assert a['trace_sha256']==b['trace_sha256'] and a['trace_sha256']
                    assert int(a['requests'])==int(b['requests'])==int(a['trace_steps'])==int(b['trace_steps'])==3000
                    ac=float(a['safe_acceptance_rate'])*30;bc=float(b['safe_acceptance_rate'])*30
                    assert abs(ac-round(ac))<1e-8 and abs(bc-round(bc))<1e-8
                    d=int(round(ac))-int(round(bc));ds.append(d)
                    allpairs.append(dict(topology=t,scenario=sc,baseline=baseline,seed=seed,trace_sha256=a['trace_sha256'],requests=3000,harp_safe_count=int(round(ac)),baseline_safe_count=int(round(bc)),delta_count=d,delta_pp=d/30))
                seed0=20261121+2*(3*ti+si)+bi;rng=random.Random(seed0)
                boot=sorted(sum(ds[rng.randrange(20)] for _ in range(20))/600 for _ in range(20000))
                result=dict(topology=t,scenario=sc,baseline=baseline,n_pairs=20,mean_delta_pp=statistics.mean(ds)/30,sample_sd_delta_pp=statistics.stdev(ds)/30,ci95_low_pp=boot[499],ci95_high_pp=boot[19499],bootstrap_seed=seed0)
                result.update(exact(ds));out.append(result)
    for baseline in ('saf_h','cspf'):
        fam=[r for r in out if r['baseline']==baseline];ordered=sorted(fam,key=lambda x:x['raw_p']);running=0
        for i,row in enumerate(ordered):
            running=max(running,min(1.,(9-i)*row['raw_p']));row['holm_p']=running
            assert row['holm_p']>=row['raw_p'] and 0<=row['holm_p']<=1
        assert [x['holm_p'] for x in ordered]==sorted(x['holm_p'] for x in ordered)
    save('table3_paired_inputs.csv',allpairs);save('table3_statistics.csv',out);save('table2_crosscheck.csv',table2)
    tex=[]
    for baseline,label in [('saf_h','SAF-H'),('cspf','CSPF')]:
        for r in out:
            if r['baseline']!=baseline:continue
            tex.append(f"{label} & {NAMES[r['topology']]} & {PROFILES[r['scenario']]} & {r['mean_delta_pp']:.3f} & [{r['ci95_low_pp']:.3f}, {r['ci95_high_pp']:.3f}] & {r['holm_p']:.3g} & {r['rank_biserial']:.3f} "+r'\\')
    (OUT/'table3_rows.tex').write_text('\n'.join(tex)+'\n')
    counts={b:dict(wins=sum(r['mean_delta_pp']>0 and r['holm_p']<.05 for r in out if r['baseline']==b),losses=sum(r['mean_delta_pp']<0 and r['holm_p']<.05 for r in out if r['baseline']==b),inconclusive=sum(r['holm_p']>=.05 for r in out if r['baseline']==b)) for b in ('saf_h','cspf')}
    raw_sources={}
    for t in TOPS:
        raw=list((ROOT/'AIO-mesh-submit-2/results/evidence/multinode_benchmark_20261120_084017'/t).glob('*/all_seed_summary.csv'))
        assert len(raw)==1
        rawrows=list(csv.DictReader(raw[0].open()))
        keys=lambda rr:{(r['algorithm'],r['scenario'],r['seed']):(r['safe_acceptance_rate'],r['trace_sha256']) for r in rr}
        assert keys(rawrows)==keys([r for r in rows if r['topology']==t])
        raw_sources[str(raw[0].relative_to(ROOT))]=hashlib.sha256(raw[0].read_bytes()).hexdigest()
    manifest=dict(source=str(SOURCE.relative_to(ROOT)),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),original_seed_sources=raw_sources,method='All 2^m sign assignments, two-sided absolute signed-rank distance from null center; zeros omitted, average absolute ranks for ties. All-zero: p=1, r=0; retained in Holm family.',numeric_handling='Unrounded safe-acceptance percentages are verified against the integer count lattice (3000 offered requests; absolute reconstruction tolerance 1e-8 request). Zeros and ties are exact on integer count differences; no tolerance merging of distinct observations.',bootstrap='20000 paired resamples with Python random.Random; seed per comparison in CSV; empirical inverse-CDF percentiles (order statistics 500 and 19500).',holm='Separate nine-contrast families, including any all-zero contrast.',counts=counts)
    (OUT/'table3_manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(counts));print('\n'.join(tex))
if __name__=='__main__':main()
