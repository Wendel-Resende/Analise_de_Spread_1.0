import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from src.utils.stock_data import get_stock_data
from src.utils.spread_analysis import analyze_pair
from src.utils.visualization import create_spread_chart

def render_pair_analysis():
    st.subheader("📊 Análise de Par Específico")
    
    col1, col2 = st.columns(2)
    stock_a = col1.text_input("Ação A", value="PETR3").upper()
    stock_b = col2.text_input("Ação B", value="PETR4").upper()
    
    col1, col2, col3 = st.columns(3)
    start_date = col1.date_input("Data Inicial", datetime.now() - timedelta(days=365))
    end_date = col2.date_input("Data Final", datetime.now())
    spread_min = col3.number_input("Alvo de abertura por ação (R$)", min_value=0.01, value=0.20, step=0.01)
    
    return_target = st.number_input("Alvo de fechamento por ação (R$)", min_value=0.01, value=0.20, step=0.01)
    quantity = st.number_input("Quantidade de ações", min_value=1, value=1)
    operational_cost = st.number_input("Custo por ordem (R$)", min_value=0.0, value=5.0, step=0.5)
    
    if st.button("Analisar Par"):
        try:
            with st.spinner('Analisando par de ações...'):
                stock_data_a = get_stock_data(stock_a, start_date, end_date)
                stock_data_b = get_stock_data(stock_b, start_date, end_date)
                
                analysis = analyze_pair(stock_data_a, stock_data_b, spread_min, operational_cost, quantity, return_target)
                
                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Spread Médio", f"R$ {analysis['Spread_Mean']:.2f}")
                col2.metric("Ciclos completos", analysis['Total_Opportunities'])
                col3.metric("Resultado líquido", f"R$ {analysis['Total_Return']:.2f}")
                col4.metric("Correlação", f"{analysis['Correlation']:.2f}")
                
                if analysis['Cycles']:
                    st.dataframe(pd.DataFrame(analysis['Cycles']))
                st.caption('Máximas diárias; ciclos incompletos não entram no resultado. Cinco ordens por ciclo.')
                aligned = pd.concat([stock_data_a.rename('A'), stock_data_b.rename('B')], axis=1).dropna()
                df = pd.DataFrame({'Data': aligned.index, 'Spread': (aligned['A'] - aligned['B']).abs()})
                
                fig = create_spread_chart(df, None, stock_a, stock_b)
                st.pyplot(fig)
                
        except Exception as e:
            st.error(f"Erro na análise: {str(e)}")