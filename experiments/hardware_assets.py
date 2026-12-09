"""Build a standalone figure and LaTeX table from a validated hardware session."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path

LABELS = {'cenfl':'CenFL','round_robin':'RR','lottery':'Lottery','hysteresis':'HR','adaptive':'Adaptive'}


def build(session):
    session = Path(session)
    if not session.resolve().is_relative_to(Path('results').resolve()):
        raise ValueError('session must be under results/')
    validation = json.loads((session/'validation.json').read_text(encoding='utf-8'))
    if not validation['passed']:
        raise ValueError('hardware validation failed')
    with (session/'summary.csv').open(encoding='utf-8',newline='') as handle:
        rows = list(csv.DictReader(handle))
    index = {(r['method'],r['variant'],r['metric']):r for r in rows
             if float(r['alpha']) == .5 and r['variant'] in LABELS}
    def stat(method,variant,metric,scale=1):
        row = index.get((method,variant,metric))
        if row is None:
            return '--'
        avg = float(row['mean'])*scale
        sd = row['std']
        return f'{avg:.2f}' + (rf' $\pm$ {float(sd)*scale:.2f}' if sd else '')
    lines = [r'\begin{table}[ht]',r'\centering',r'\small',
             r'\caption{Measured UCI HAR hardware runs at $\alpha=0.5$: eight rounds, four logical clients, '
             r'1200 training samples. Values are mean $\pm$ sample standard deviation; n is the number of seeds. '
             r'Payload excludes initialization and transport overhead. Wall includes startup and evaluation.}',
             r'\resizebox{\linewidth}{!}{%',r'\begin{tabular}{llrrrrr}',r'\hline',
             r'Method & Variant & n & Accuracy (\%) & F1 (\%) & Payload (MiB) & Wall (s) \\',r'\hline']
    for method in ('fedavg','fedavgm','fedadam'):
        for variant,label in LABELS.items():
            row = index.get((method,variant,'accuracy'))
            if row:
                lines.append(f"{method} & {label} & {row['n']} & {stat(method,variant,'accuracy',100)} & "
                             f"{stat(method,variant,'macro_f1',100)} & {stat(method,variant,'total_bytes',1/2**20)} & "
                             + stat(method,variant,'wall_seconds') + r' \\')
    lines += [r'\hline',r'\end{tabular}}',r'\end{table}']
    (session/'table.tex').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    (session/'numbers.tex').write_text(
        rf"\newcommand{{\hardwareRuns}}{{{validation['runs_read']}}}"+'\n',encoding='utf-8')
    for folder in sorted(session.iterdir()):
        events = folder/'events.jsonl'
        if events.is_file() and folder.name.startswith('semifl-'):
            decisions = [json.loads(line) for line in events.read_text(encoding='utf-8').splitlines()]
            score = next((e for e in decisions if e['type']=='aggregator_selected' and e.get('resources') and e.get('terms')), None)
            if score:
                (session/'score_example.json').write_text(json.dumps({'run_id':folder.name,**score},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
                break
    # Keep the existing panel's result schema; only clean runs enter this table.
    dashboard = session/'dashboard'
    dashboard.mkdir(exist_ok=True)
    compatible = []
    metrics = {'accuracy':'test_accuracy','macro_f1':'test_macro_f1'}
    for row in rows:
        variant = row['variant']
        compatible.append({**{k:row[k] for k in ('dataset','alpha','method','mean','std','n')},
                           'paradigm':variant if variant in ('cenfl','traditional') else 'semifl',
                           'policy':variant if variant not in ('cenfl','traditional') else '',
                           'metric':metrics.get(row['metric'],row['metric'])})
    with (dashboard/'summary.csv').open('w',encoding='utf-8',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=list(compatible[0]))
        writer.writeheader()
        writer.writerows(compatible)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    fig,axes=plt.subplots(1,3,figsize=(13,4),layout='constrained')
    methods=[m for m in ('fedavg','fedavgm','fedadam') if (m,'cenfl','accuracy') in index]
    x=np.arange(len(LABELS))
    colors=('#0072B2','#D55E00','#009E73')
    for ax,metric,scale,title in zip(axes,('macro_f1','total_bytes','wall_seconds'),(100,1/2**20,1),
                                    ('F1 macro (%)','Payload lógico (MiB)','Duración completa (s)')):
        for i,method in enumerate(methods):
            vals=[index.get((method,v,metric)) for v in LABELS]
            means=[float(r['mean'])*scale if r else float('nan') for r in vals]
            stds=[float(r['std'])*scale if r and r['std'] else 0 for r in vals]
            ax.bar(x+(i-(len(methods)-1)/2)*.23,means,width=.23,yerr=stds,capsize=2,
                   label=method,color=colors[i])
        ax.set_xticks(x,list(LABELS.values()),rotation=25)
        ax.set_title(title)
        ax.grid(axis='y',alpha=.2)
        ax.set_axisbelow(True)
    axes[0].legend(fontsize=8)
    fig.suptitle('UCI HAR · TCP medido · α=0.5 · media ± desviación entre semillas')
    fig.savefig(session/'comparison.png',dpi=160)
    plt.close(fig)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--session',required=True)
    args=parser.parse_args(argv)
    build(args.session)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
