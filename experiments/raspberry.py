"""Reproducible hardware acceptance runs; all outputs live under results/."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import time

from experiments.grid import config_key
from semifl.policies import SCORE_WEIGHTS
from semifl.types import METHODS, POLICIES, Fault, RunConfig


def plan(profile):
    if profile not in ('smoke', 'pi', 'lan'):
        raise ValueError(profile)
    base = RunConfig(dataset='synthetic' if profile == 'smoke' else 'har', runtime='tcp',
                     max_train=600 if profile == 'smoke' else 1200,
                     rounds=2 if profile == 'smoke' else 8)
    variants = [('cenfl', 'round_robin')] + [('semifl', p) for p in POLICIES]
    jobs = []
    for method in (METHODS if profile == 'pi' else ('fedavg',)):
        for seed in ((11, 22, 33) if profile == 'pi' else (11,)):
            for paradigm, policy in variants:
                cfg = replace(base, method=method, seed=seed, paradigm=paradigm, policy=policy)
                jobs.append((config_key(cfg), cfg))
    if profile == 'pi':
        for alpha in (0.1, 10.0):
            for paradigm, policy in variants:
                cfg = replace(base, alpha=alpha, paradigm=paradigm, policy=policy)
                jobs.append((config_key(cfg), cfg))
        for seed in (11, 22, 33):
            cfg = replace(base, paradigm='traditional', seed=seed)
            jobs.append((config_key(cfg), cfg))
    if profile != 'smoke':
        for paradigm, policy in variants:
            cfg = replace(base, paradigm=paradigm, policy=policy, faults=[
                Fault(3, 'server' if paradigm == 'cenfl' else 'aggregator', phase='aggregate'),
                *([Fault(5, 'server', action='up')] if paradigm == 'cenfl' else [])])
            jobs.append(('fault-' + config_key(cfg), cfg))
        cfg = replace(base, policy='adaptive', faults=[Fault(3, 'c4'), Fault(5, 'c4', action='up')])
        jobs.append(('reconnect-' + config_key(cfg), cfg))
    return jobs


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def audit_run(cfg, summary, events):
    """Return acceptance failures, including independent reconstruction of the score."""
    errors = []
    def check(ok, message):
        if not ok:
            errors.append(message)
    check(summary.get('status') == 'completed', 'status')
    check(summary.get('config') == cfg.to_dict(), 'config')
    expected_kind = 'modelled' if cfg.paradigm == 'traditional' else 'measured'
    check(summary.get('time_kind') == expected_kind, 'time_kind')
    commits = [e for e in events if e['type'] == 'round_committed']
    check(len(commits) == summary.get('rounds_committed'), 'commit_count')
    check(len({e['round'] for e in commits}) == len(commits), 'duplicate_commit')
    check([e['seq'] for e in events] == list(range(1, len(events) + 1)), 'event_sequence')
    check(bool(events) and events[-1]['type'] == 'run_finished', 'finished_event')
    check(sum(e['type'] == 'run_finished' for e in events) == 1, 'finished_count')
    if not cfg.faults:
        check(len(commits) == cfg.rounds, 'all_rounds')
    check(summary.get('test') is not None and all(math.isfinite(v) for v in summary['test'].values()), 'test_metrics')
    if cfg.paradigm == 'traditional':
        return errors
    total = summary['total_bytes']
    check(total == sum(summary['bytes'].values()), 'byte_sum')
    updates = sum(len(e['participants']) for e in commits)
    check(updates == summary['updates_ok'], 'accepted_updates')
    check(math.isclose(summary['updates_per_mib'], updates * 2**20 / total), 'updates_per_mib')
    if not cfg.faults:
        fanout = cfg.clients if cfg.paradigm == 'cenfl' else cfg.clients - 1
        check(total == 2 * fanout * cfg.rounds * summary['model_bytes']
              + summary['handoffs'] * summary['state_bytes'], 'payload_formula')
        check(all(len(e['participants']) == cfg.clients for e in commits), 'participants')
    elif any(f.phase == 'aggregate' for f in cfg.faults):
        if cfg.paradigm == 'cenfl':
            check(summary['rounds_skipped'] >= 1, 'server_outage_skips')
        else:
            check(summary['failovers'] >= 1, 'aggregator_failover')
            check(len(commits) == cfg.rounds, 'failover_completes_rounds')
            check(summary['bytes']['wasted'] > 0, 'failed_attempt_payload')
    else:
        by_round = {e['round']: e for e in commits}
        check('c4' not in by_round.get(3, {}).get('participants', ['c4']), 'client_down')
        check('c4' in by_round.get(5, {}).get('participants', []), 'client_returns')
    picks, tries, oks = defaultdict(int), defaultdict(int), defaultdict(int)
    last_pick = None
    for event in events:
        kind = event['type']
        if kind == 'aggregator_selected' and cfg.policy == 'adaptive' and cfg.paradigm == 'semifl':
            scores = {}
            for cid, res in event.get('resources', {}).items():
                if res['cpu'] is None or res['ram'] is None:
                    continue
                factors = {'cpu_free': 1-res['cpu']/100, 'ram_free': 1-res['ram']/100,
                           'network': 1/(1+res['latency_ms']/100),
                           'reliability': oks[cid]/tries[cid] if tries[cid] else 1,
                           'fairness': 1/(1+picks[cid])}
                terms = {k: SCORE_WEIGHTS[k]*v for k, v in factors.items()}
                scores[cid] = sum(terms.values())
                check(all(math.isclose(event['terms'][cid][k], v, abs_tol=1e-6) for k, v in terms.items()), 'score_terms')
                check(math.isclose(event['scores'][cid], scores[cid], abs_tol=1e-6), 'score_total')
            check(bool(scores), 'measured_score_required')
            if scores:
                check(event['aggregator'] == max(sorted(scores), key=scores.get), 'score_winner')
            last_pick = event['aggregator']
            picks[last_pick] += 1
        elif kind == 'failover' and event['failed'] == last_pick:
            tries[last_pick] += 1
        elif kind == 'round_committed':
            tries[event['aggregator']] += 1
            oks[event['aggregator']] += 1
    return errors


def provenance():
    files = sorted(p for folder in ('semifl', 'common', 'experiments') for p in Path(folder).glob('*.py'))
    return {'utc': datetime.now(timezone.utc).isoformat(), 'host': platform.node(),
            'platform': platform.platform(), 'python': platform.python_version(),
            'packages': {name: importlib.metadata.version(name) for name in ('torch','numpy','cryptography','psutil')},
            'source_sha256': {p.as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
            'data_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in Path('data/raw').glob('*') if p.is_file()},
            'ram_bytes': __import__('psutil').virtual_memory().total}


def report(out, jobs):
    import csv
    from statistics import mean, stdev
    rows, failures, groups = [], {}, defaultdict(list)
    for key, cfg in jobs:
        folder = out / key
        try:
            summary = read_json(folder/'summary.json')
            events = [json.loads(line) for line in (folder/'events.jsonl').read_text(encoding='utf-8').splitlines()]
            errors = audit_run(cfg, summary, events)
            if errors:
                failures[key] = errors
            row = {'run_id': key, 'dataset': cfg.dataset, 'method': cfg.method,
                   'variant': cfg.paradigm if cfg.paradigm != 'semifl' else cfg.policy,
                   'alpha': cfg.alpha, 'seed': cfg.seed, 'faults': bool(cfg.faults),
                   **{k:summary.get(k) for k in ('time_kind','rounds_committed','rounds_skipped','total_bytes',
                     'seconds_total','seconds_comm','wall_seconds','handoffs','failovers','jain','updates_per_mib')},
                   **{k: (summary.get('test') or {}).get(k) for k in ('accuracy','macro_f1','loss')}}
            rows.append(row)
            if not cfg.faults and cfg.paradigm != 'traditional':
                groups[(cfg.dataset,cfg.alpha,cfg.method,cfg.seed)].append((key,summary['test']))
        except Exception as exc:
            failures[key] = [f'{type(exc).__name__}: {exc}']
    for cell, values in groups.items():
        baseline = values[0][1]
        for key, metrics in values[1:]:
            if not all(math.isclose(metrics[k], baseline[k], abs_tol=1e-6) for k in baseline):
                failures.setdefault(key, []).append(f'quality_parity:{cell}')
    validation = {'passed': not failures, 'runs_planned': len(jobs), 'runs_read': len(rows), 'failures': failures}
    (out/'validation.json').write_text(json.dumps(validation, indent=2)+'\n', encoding='utf-8')
    if rows:
        with (out/'runs.csv').open('w', newline='', encoding='utf-8') as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    grouped = defaultdict(list)
    for row in rows:
        if not row['faults']:
            grouped[(row['dataset'],row['alpha'],row['method'],row['variant'])].append(row)
    aggregates = []
    for (dataset,alpha,method,variant), cell in grouped.items():
        for metric in ('accuracy','macro_f1','total_bytes','seconds_total','wall_seconds','handoffs','jain','updates_per_mib'):
            vals = [r[metric] for r in cell if r[metric] is not None]
            if vals:
                paradigm = variant if variant in ('cenfl', 'traditional') else 'semifl'
                policy = '' if paradigm != 'semifl' else variant
                aggregates.append(dict(dataset=dataset, paradigm=paradigm, policy=policy,
                                       method=method, alpha=alpha, metric=metric,
                                       mean=mean(vals), std=stdev(vals) if len(vals)>1 else None,
                                       n=len(vals)))
    if aggregates:
        with (out/'summary.csv').open('w',newline='',encoding='utf-8') as handle:
            writer=csv.DictWriter(handle,fieldnames=list(aggregates[0]))
            writer.writeheader()
            writer.writerows(aggregates)
    lines = ['# Pruebas de hardware', '', f'Validación: {"PASS" if validation["passed"] else "FAIL"}. '
             f'{len(rows)}/{len(jobs)} corridas leídas.', '',
             'Configuración exacta: `plan.json`. Equipo, versiones y hashes: `environment.json`. '
             'Ejecutadas por el operador mediante SSH. Los procesos de clientes y servidor son roles lógicos. '
             'La topología y los equipos adicionales figuran en `session.json`.', '',
             '| Corrida | Accuracy | F1 macro | MiB de payload | Tiempo de fases (s) | Wall (s) | Relevos |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for row in rows:
        lines.append(f"| {row['run_id']} | {row['accuracy'] or 0:.4f} | {row['macro_f1'] or 0:.4f} | "
                     f"{(row['total_bytes'] or 0)/2**20:.3f} | {row['seconds_total'] or 0:.3f} | "
                     f"{row['wall_seconds'] or 0:.3f} | {row['handoffs']} |")
    lines += ['', 'Los bytes son tensores del protocolo, excluyen inicialización, cifrado, framing, sondas y control; '
              'no son tráfico de interfaz. El tiempo de fases suma máximos por fase; no es duración de pared '
              'y omite arranque, evaluación y trabajo de intentos fallidos. `wall_seconds` mide la corrida completa. '
              'Tradicional conserva tiempos de fases modelados; no compararlos con TCP. '
              'Alpha 10 aproxima IID; no es una partición IID exacta. '
              'Una sola semilla es un piloto, no una estimación de variabilidad. '
              'CPU y RAM son del host compartido; RTT incluye procesamiento y la ventana de muestreo de 100 ms. '
              'La paridad comprueba métricas, no identidad bit a bit de pesos.', '']
    (out/'README.md').write_text('\n'.join(lines), encoding='utf-8')
    return validation


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', choices=('smoke','pi','lan'), default='pi')
    parser.add_argument('--out', required=True)
    parser.add_argument('--hub-port', type=int)
    parser.add_argument('--key', default='secret.key')
    parser.add_argument('--require-remote', default='c4')
    parser.add_argument('--analyze-only', action='store_true')
    args = parser.parse_args(argv)
    out = Path(args.out).resolve()
    if not out.is_relative_to(Path('results').resolve()):
        parser.error('--out debe estar dentro de results/')
    jobs = plan(args.profile)
    if args.analyze_only:
        return 0 if report(out, jobs)['passed'] else 1
    out.mkdir(parents=True, exist_ok=True)
    if (out/'plan.json').exists():
        parser.error('la sesión ya existe; use otra carpeta o --analyze-only')
    os.environ['SEMIFL_THREADS'] = '1'
    import torch
    from semifl.runner import run
    torch.set_num_threads(1)
    (out/'plan.json').write_text(json.dumps({k:c.to_dict() for k,c in jobs},indent=2)+'\n',encoding='utf-8')
    (out/'environment.json').write_text(json.dumps(provenance(),indent=2)+'\n',encoding='utf-8')
    hub = None
    try:
        if args.hub_port:
            from common.protocol import load_key
            from semifl.hub import Hub
            hub = Hub('0.0.0.0',args.hub_port,load_key(args.key))
            deadline = time.monotonic()+180
            print(f'Esperando {args.require_remote} en el hub {args.hub_port}',flush=True)
            while args.require_remote not in hub.connected():
                if time.monotonic()>deadline:
                    raise TimeoutError('remote client not connected')
                time.sleep(.2)
        session = {'topology': 'hub relay' if hub else 'single host TCP loopback',
                   'remote_peers': dict(hub.peers) if hub else {}, 'profile': args.profile}
        (out/'session.json').write_text(json.dumps(session,indent=2)+'\n',encoding='utf-8')
        for i,(key,cfg) in enumerate(jobs,1):
            print(f'[{i}/{len(jobs)}] {key}',flush=True)
            try:
                if hub and args.require_remote not in hub.connected():
                    raise RuntimeError('required remote disconnected; refusing local fallback')
                summary = run(cfg,out_root=out,run_id=key)
                print(json.dumps({k:summary.get(k) for k in ('status','test','wall_seconds')}),flush=True)
            except Exception as exc:
                print(f'ERROR {key}: {exc}',flush=True)
    finally:
        if hub:
            hub.close()
    result = report(out,jobs)
    print(json.dumps(result),flush=True)
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
