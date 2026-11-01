"""Simulação de trocas entre dois ativos usando máximas diárias."""
import pandas as pd


def analyze_pair(stock_data_a: pd.Series, stock_data_b: pd.Series, spread_min: float,
                 operational_cost: float = 5.0, quantity: int = 1,
                 return_target: float | None = None) -> dict:
    """Entra no ativo mais caro, troca na abertura e recompõe no fechamento.

    Apenas uma observação por data é usada; etapas ocorrem em datas distintas.
    O custo é cobrado por ordem executada, cinco vezes por ciclo completo.
    """
    if spread_min <= 0 or (return_target is not None and return_target <= 0):
        raise ValueError('Os alvos devem ser maiores que zero')
    if operational_cost < 0 or quantity < 1:
        raise ValueError('Custo e quantidade inválidos')
    return_target = spread_min if return_target is None else return_target
    df = pd.concat([stock_data_a.rename('Stock_A'), stock_data_b.rename('Stock_B')], axis=1).dropna().sort_index()
    if df.empty:
        raise ValueError('Não existem datas com preços para ambos os ativos')
    if df.index.has_duplicates:
        raise ValueError('Os dados devem conter apenas um preço por data e ativo')
    df['Difference'] = (df.Stock_A - df.Stock_B).abs()
    cycles = []
    state = 'entry'
    for day, row in df.iterrows():
        a, b = float(row.Stock_A), float(row.Stock_B)
        if state == 'entry':
            expensive = 'A' if a >= b else 'B'
            initial = (a - b) if expensive == 'A' else (b - a)
            entry_day = day
            state = 'opening'
        else:
            # Preserve asset identity even if prices cross.
            spread = (a - b) if expensive == 'A' else (b - a)
            if state == 'opening' and spread - initial >= spread_min - 1e-9:
                opening, opening_day = spread, day
                state = 'closing'
            elif state == 'closing' and opening - spread >= return_target - 1e-9:
                gross = (opening - initial + opening - spread) * quantity
                cycles.append({'Entrada': entry_day, 'Troca': opening_day, 'Recompra': day,
                               'Ativo inicial': expensive, 'Spread entrada': initial,
                               'Spread troca': opening, 'Spread recompra': spread,
                               'Retorno bruto': gross, 'Custos': 5 * operational_cost,
                               'Retorno líquido': gross - 5 * operational_cost})
                state = 'entry'
    returns = [cycle['Retorno líquido'] for cycle in cycles]
    return {'Spread_Mean': df.Difference.mean(), 'Spread_Max': df.Difference.max(),
            'Total_Opportunities': len(cycles),
            'Average_Return': sum(returns) / len(returns) if returns else 0,
            'Total_Return': sum(returns), 'Correlation': df.Stock_A.corr(df.Stock_B),
            'Cycles': cycles, 'Open_State': state}
