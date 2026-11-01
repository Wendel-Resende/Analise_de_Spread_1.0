# Stock Spread Analyzer

Aplicação experimental para análise de pares de ações e oportunidades de spread.

## Aplicações

O projeto contém duas interfaces:

- Streamlit: `src/app.py`
- React/Vite: interface web em `src/main.tsx`

A interface React depende de uma API externa compatível com `GET /analyze-pair`. Configure o endereço com `VITE_API_URL`; o padrão é `/api`.

## Desenvolvimento

```bash
npm ci --legacy-peer-deps
npm run dev
```

## Validação frontend

```bash
npm run lint
npm run build
npm audit
```

## Streamlit

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
streamlit run src/app.py
```

No Windows, use `.venv\\Scripts\\python.exe` e `.venv\\Scripts\\streamlit.exe`.

## Dados de mercado

A função de aquisição em `src/utils/stock_data.py` deve ser conectada a uma fonte de mercado autorizada antes de uso operacional. Resultados de spread são pesquisa e não constituem recomendação de investimento.

## Simulação de ciclos no Streamlit

A análise alinha as máximas diárias pelas datas disponíveis nos dois arquivos CSV. Na primeira data disponível de cada ciclo, assume a compra de uma quantidade do ativo mais caro. Em uma data posterior, vende esse ativo e compra a mesma quantidade do outro quando o spread entre os mesmos ativos aumenta pelo alvo de abertura. Em outra data posterior, vende o segundo e recompra o primeiro quando o spread cai pelo alvo de fechamento. Após um ciclo completo, uma nova simulação independente começa na próxima data disponível.

Os dois alvos são valores por ação e são configuráveis. O resultado bruto do ciclo é a soma das variações do spread nas duas trocas multiplicada pela quantidade. O resultado líquido subtrai cinco custos fixos por ordem (compra inicial e duas ordens em cada troca). Ciclos incompletos são excluídos. As máximas dos ativos podem ocorrer em horários diferentes e não representam necessariamente preços simultâneos executáveis.

A lista do ranking usa os 76 códigos da carteira IBOV enviada pelo usuário, datada de 03/11/2026, e forma todas as combinações entre eles. O ranking requer os CSVs locais dos ativos selecionados.
