"""Validação independente do DCKP via CP-SAT (Google OR-Tools).
Uso: python validacao_4I5_cpsat.py CAMINHO_DA_INSTANCIA --seconds 60
IDs na saída são os IDs originais do arquivo (base 1).
"""
import argparse
import json
from pathlib import Path
from itertools import combinations


def read_instance(path):
    t = list(map(int, Path(path).read_text().split()))
    n, m, capacity = t[:3]
    if n <= 0 or m < 0 or capacity < 0 or len(t) != 3+2*n+2*m:
        raise ValueError('Cabeçalho ou quantidade de valores inconsistente')
    profits, weights = t[3:3+n], t[3+n:3+2*n]
    if min(weights) < 0:
        raise ValueError('Peso negativo')
    edges = set()
    for i, j in zip(t[3+2*n::2], t[4+2*n::2]):
        if not (1 <= i <= n and 1 <= j <= n) or i == j:
            raise ValueError('Aresta inválida')
        edge = tuple(sorted((i-1, j-1)))
        if edge in edges:
            raise ValueError('Aresta duplicada')
        edges.add(edge)
    return n, m, capacity, profits, weights, edges


def verify(items, instance):
    n, _, c, p, w, edges = instance
    assert len(set(items)) == len(items) and all(0 <= i < n for i in items)
    profit, weight = sum(p[i] for i in items), sum(w[i] for i in items)
    conflicts = sum(tuple(sorted(pair)) in edges for pair in combinations(items, 2))
    return dict(items=[i+1 for i in sorted(items)], profit=profit, weight=weight,
                conflicts=conflicts, feasible=(weight <= c and conflicts == 0))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('instance')
    ap.add_argument('--seconds', type=float, default=60)
    ap.add_argument('--workers', type=int, default=1)
    args = ap.parse_args()
    if args.seconds <= 0 or args.workers <= 0:
        ap.error('seconds e workers devem ser positivos')
    data = read_instance(args.instance)
    n,m,c,p,w,edges = data
    print(json.dumps(dict(n=n,m=m,capacity=c,density=2*m/(n*(n-1)) if n>1 else 0)))
    # Certificados encontrados na auditoria independente de 4I5.
    known = [235,291,328,341,342,362,388,400,417,449,452,455,465,480,490]
    stalled = [65,170,185,247,250,261,463,486,492,498,499,500]
    if (n,m,c) == (500,49561,1800):
        for label, ids in [('reproducao_957', stalled), ('certificado_1354', known)]:
            checked = verify([i-1 for i in ids], data)
            print(json.dumps(dict(label=label, **checked)))
            assert checked['feasible'] and checked['profit'] == (957 if label=='reproducao_957' else 1354)
    # Importação após as verificações, para que os certificados também possam
    # ser conferidos em uma instalação sem OR-Tools.
    from ortools.sat.python import cp_model
    import ortools
    model = cp_model.CpModel()
    x = [model.new_bool_var(f'x_{i+1}') for i in range(n)]
    model.add(sum(w[i]*x[i] for i in range(n)) <= c)
    for i,j in sorted(edges):
        model.add(x[i]+x[j] <= 1)
    model.maximize(sum(p[i]*x[i] for i in range(n)))
    # Não usamos dica de solução: busca independente pelo solver.
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = args.seconds
    solver.parameters.num_search_workers = args.workers
    solver.parameters.random_seed = 162
    status = solver.solve(model)
    result = dict(ortools_version=ortools.__version__,status=solver.status_name(status),
                  seconds_limit=args.seconds,workers=args.workers,seed=162,wall_time=solver.wall_time)
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result['upper_bound'] = solver.best_objective_bound
        result.update(verify([i for i in range(n) if solver.value(x[i])], data))
        assert result['feasible'] and result['profit'] == round(solver.objective_value)
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
