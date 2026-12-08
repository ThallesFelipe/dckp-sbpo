"""Gera o Apêndice A a partir das 500 execuções originais e dos BKS adotados.
Uso: python reprodutibilidade/gerar_apendice.py (requer pandas).
"""
from pathlib import Path
import pandas as pd

root = Path(__file__).resolve().parent
runs = pd.read_csv(root / 'results_ILS_20260810_151102.csv', comment='#')
bks = pd.read_csv(root / 'bks_wei2023.csv').set_index('instance')['bks']
assert len(runs) == 500 and runs.instance.nunique() == 100
assert runs.groupby('instance').size().eq(5).all()
assert runs.seed.nunique() == 500 and runs.algorithm.eq('ILS').all()
assert runs.valid.astype(str).str.lower().eq('true').all()
assert (runs.weight <= runs.capacity).all() and runs.time_ms.eq(1000000).all()
assert bks.index.is_unique and (bks > 0).all() and set(runs.instance) == set(bks.index)
d = runs.groupby('instance').profit.agg(best='max', mean='mean', sd='std').join(bks)
d['gap_best'] = 100 * (d.bks - d.best) / d.bks
d['gap_mean'] = 100 * (d.bks - d['mean']) / d.bks
assert round(d.gap_best.mean(), 2) == 2.72 and round(d.gap_mean.mean(), 2) == 3.06
assert (d.gap_best <= 1).sum() == 41 and (d.gap_best <= 2).sum() == 84
assert (d.sd == 0).sum() == 12 and (d.gap_best <= 0).sum() == 0

intro = r'''% Gerado por reprodutibilidade/gerar_apendice.py.
\chapter{Resultados individuais dos experimentos preliminares}
\label{ap:resultados_individuais}

As Tabelas~\ref{tab:ap_resultados_1} a~\ref{tab:ap_resultados_4} apresentam os resultados das cinco execuções originais do ILS para cada uma das 100 instâncias do DCKP-Set I, organizadas por classe. São informados o valor de referência (BKS), o melhor lucro, o lucro médio, o desvio-padrão amostral dos lucros e os desvios percentuais definidos na Seção~\ref{sec:experimentos}. Os valores decimais são apresentados com duas casas; os indicadores agregados do Capítulo~\ref{resultado} foram calculados antes do arredondamento. Os testes exploratórios da instância $4I_5$ não integram estas tabelas.
'''
header = r'''\begin{table}[H]
    \centering
    \caption{Resultados individuais do ILS -- classes %s a %s}
    \label{tab:ap_resultados_%s}
    \small
    \setlength{\tabcolsep}{5pt}
    \renewcommand{\arraystretch}{1.14}
    \begin{tabular}{lrrrrrr}
        \toprule
        \textbf{Instância} & \textbf{BKS} &
        \shortstack{\textbf{Melhor}\\\textbf{lucro}} &
        \shortstack{\textbf{Lucro}\\\textbf{médio}} &
        $\boldsymbol{\sigma_i}$ &
        \shortstack{\textbf{Gap melhor}\\\textbf{(\%%)}} &
        \shortstack{\textbf{Gap médio}\\\textbf{(\%%)}} \\
        \midrule
'''
footer = r'''        \bottomrule
    \end{tabular}

    \vspace{0.2cm}
    \begin{minipage}{0.95\textwidth}
        \footnotesize
        Fonte: elaboração própria, com base nos resultados preliminares de \citeonline{Carvalho2026} e nos valores de referência de \citeonline{Wei2023}.
    \end{minipage}
\end{table}
'''

def fmt(v):
    return f'{v:.2f}'.replace('.', ',')

parts = [intro]
for block, start in enumerate(range(1, 21, 5), 1):
    if block > 1:
        parts.append(r'\clearpage' + '\n')
    parts.append(header % (start, start + 4, block))
    for a in range(start, start + 5):
        if a != start:
            parts.append('        \\addlinespace[2pt]\n')
        for y in range(1, 6):
            row = d.loc[f'{a}I{y}']
            parts.append(f'        ${a}I_{y}$ & {int(row.bks)} & {int(row.best)} & {fmt(row["mean"])} & {fmt(row.sd)} & {fmt(row.gap_best)} & {fmt(row.gap_mean)} \\\\' + '\n')
    parts.append(footer)

out = root.parent / 'PosTextuais' / 'ApendiceA-Resultados.tex'
out.parent.mkdir(exist_ok=True)
out.write_text('\n'.join(parts), encoding='utf-8')
print(f'Gerado: {out} (100 instâncias).')
