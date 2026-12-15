#!/usr/bin/env python3
"""Read-only reconciliation of retained mask, timing, lifecycle and QoS records."""
import csv,hashlib,json,statistics
from pathlib import Path
from collections import defaultdict
R=Path(__file__).resolve().parents[2];O=R/'docs/AIO-mesh-rev1/evidence/version2_20261125';inputs={}
def read(path):
 p=R/path;inputs[str(path)]=hashlib.sha256(p.read_bytes()).hexdigest();return list(csv.DictReader(p.open()))
def js(path):
 p=R/path;inputs[str(path)]=hashlib.sha256(p.read_bytes()).hexdigest();return json.loads(p.read_text())
def main():
 report={};mask=[]
 for top in ('vietnam','nsfnet','geant2'):
  base=Path('AIO-mesh-submit-2/results/evidence/mentor_completion_20261121/mask')/top
  rows=read(base/'per_seed.csv');manifest=js(base/'manifest.json');assert len(rows)==20 and len({r['seed'] for r in rows})==20
  d={'topology':top}
  for k in ('steps','empty','nonempty','rejected_empty','rejected_nonempty','empty_then_feasible'):d[k]=sum(int(r[k]) for r in rows)
  assert d['steps']==d['empty']+d['nonempty']==60000 and d['rejected_nonempty']==0
  d['empty_nonrejections']=d['empty']-d['rejected_empty'];mask.append(d)
 assert [(m['empty_nonrejections'],m['empty_then_feasible']) for m in mask]==[(141,1422),(37,971),(42,556)]
 report['mask_audit']=mask
 stress=read(Path('docs/AIO-mesh-rev1/evidence/model_refresh_20261120/stress_per_seed_all_topologies.csv'))
 # All 20 seed-level P95 measurements for each Table 8(A) row.
 times=[]
 for nodes in (25,50,100):
  for policy in ('harp','saf_h'):
   rows=[r for r in stress if r['topology']==f'synthetic_{nodes}' and r['scenario']=='burst_surge' and r['algorithm']==policy+'_protected'];assert len(rows)==20
   d=dict(nodes=nodes,policy=policy,seeds=20)
   for key,col in [('candidate','mask_construction_ms_p95_ms' if policy=='harp' else 'feasible_set_ms_p95_ms'),('decision','decision_latency_p95_ms')]:
    vals=[float(r[col]) for r in rows];d[key+'_mean_ms']=statistics.mean(vals);d[key+'_sample_sd_ms']=statistics.stdev(vals)
   times.append(d)
 assert f"{times[-1]['candidate_mean_ms']:.3f}"=='405.154' and f"{times[-1]['decision_mean_ms']:.3f}"=='416.242'
 report['table8_A']=times
 base=Path('results/rev1/p1_2_simulator/crossed_matrix_1000steps_fixed');manifest=js(base/'matrix_manifest.json');rows=read(base/'per_seed.csv');assert len(rows)==480
 groups=defaultdict(list)
 for r in rows:groups[(r['topology'],r['initial_active_chains'],r['seed'])].append(r)
 assert len(groups)==240
 for key,pair in groups.items():
  assert len(pair)==2 and {r['algorithm'] for r in pair}=={'harp_protected','saf_h_protected'}
  assert len({r['trace_sha256'] for r in pair})==1
  assert all(int(r['requests'])==int(r['trace_steps'])==1000 and float(r['admitted_hard_violation_rate'])==0 for r in pair)
 assert len(list((R/base).glob('synthetic_*/chains_*/seed_*.json')))==240
 assert len(manifest['seeds'])==20 and manifest['steps_per_seed']==1000
 ranges={}
 for nodes in (25,50,100):
  for pol in ('harp','saf_h'):
   vals=[]
   for occ in (0,25,50,100):
    cells=[r for r in rows if r['topology']==f'synthetic_{nodes}' and int(r['initial_active_chains'])==occ and r['algorithm']==pol+'_protected'];assert len(cells)==20
    vals.append(statistics.mean(float(r['decision_latency_p95_ms']) for r in cells))
   ranges[f'{nodes}_{pol}']=[min(vals),max(vals)]
 report['crossed_matrix']=dict(cells=240,policy_rows=480,decision_p95_ranges_ms=ranges,background_chain_profile=manifest['background_chain_profile'])
 base=Path('results/rev1/p1_2_live_admission/20261124T091826Z');live=js(base/'manifest.json');assert live['reset_called'] is False
 assert live['baseline']['active_vnf_count']==live['final']['active_vnf_count']==18
 assert [r['generated'] for r in live['summaries']]==[10,10,10] and all(r['accepted_and_cleaned']==10 for r in live['summaries'])
 report['live_admission']=dict(requests=30,per_level=10,admission_p95_ms=[r['admission_validation_ms']['p95'] for r in live['summaries']],http_p95_ms=[r['http_latency_ms']['p95'] for r in live['summaries']],scope='Exploratory admission-only, not sustained-load tail latency.')
 base=Path('results/hil/p1_2_lifecycle_20261124/three_hour_retry');campaign=js(base/'campaign.json');assert campaign['cycle_count']==len(campaign['cycles'])==18
 count=0;gaps=[];intervals=[]
 for c in campaign['cycles']:
  assert c['returncode']==0 and all(c['checks'].values())
  f=c['flow_summary'];assert f['sent']==f['received_unique'] and not f['lost_ids'] and not f['duplicate_receive_ids']
  ev=f['events'];assert ev['ready']<=ev['steer_confirmed']<=ev['old_deleted']
  assert all(v['msd_violation']==0 for v in c['counter_delta'].values())
  cycle=(base/c['evidence']).parent
  flow=R/cycle/'flow.tsv';inputs[str(flow.relative_to(R))]=hashlib.sha256(flow.read_bytes()).hexdigest()
  packetrows=[line.rstrip('\n').replace('\\t','\t').split('\t') for line in flow.read_text().splitlines() if line]
  assert len(packetrows)==f['sent'] and len({r[0] for r in packetrows})==f['sent']
  assert all(r[4].startswith('200 ') and 'vvoc' in r[5] for r in packetrows)
  recv=[float(r[2]) for r in packetrows];send=[float(r[1]) for r in packetrows]
  gap=max(b-a for a,b in zip(recv,recv[1:]));assert abs(gap-f['longest_receive_gap_s'])<1e-6
  intervals.append(statistics.mean(b-a for a,b in zip(send,send[1:])));gaps.append(gap);count+=f['sent']
 assert count==4952 and f'{max(gaps)*1000:.1f}'=='339.8'
 report['lifecycle']=dict(cycles=18,request_ids=count,received=count,max_within_cycle_gap_ms=max(gaps)*1000,mean_send_interval_s_range=[min(intervals),max(intervals)],loss=0,duplicates=0,msd_increments=0)
 qos=[]
 for pol in ('harp','saf_h'):
  rr=[r for r in stress if r['topology']=='vietnam' and r['scenario']=='elephant_stress' and r['algorithm']==pol+'_protected'];assert len(rr)==20
  qos.append(dict(policy=pol,latency_ms=statistics.mean(float(r['avg_latency_ms']) for r in rr),sla_violation_pct=statistics.mean(float(r['sla_violation_rate']) for r in rr)))
 report['qos_vietnam_elephant']=qos
 ttl=[]
 manifests=[Path('results/rev1/e6_12h_control_plane/runs/20261117_190242/run_manifest.json'),*Path('results/hil/e2e_20261121T165951Z').glob('long_3h*/admission/*/run_manifest.json')]
 for p in manifests:
  d=js(p);assert d['telemetry_ttl_s'] is None;ttl.append(str(p))
 report['freshness']=dict(manifests_recording_TTL_unset=ttl,note='Runner manifests do not independently reconstruct effective backend TTL for every campaign; no retained freshness fault-injection campaign is claimed.')
 report['inputs_sha256']=inputs
 (O/'evidence_audit.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Validated mask audit, Table 8(A), 240/480 matrix coverage, live 30-request sweep, all 18 raw lifecycle traces/4952 IDs, QoS and archived TTL settings.')
if __name__=='__main__':main()
