import pandas as pd
import json
from typing import Dict, Any

def generate_math_gift(df: pd.DataFrame) -> str:
    """
    Gera o 'Brinde Matemático': agregações estatísticas automatizadas via Pandas
    que auxiliam a LLM a manter precisão matemática sobre os dados da planilha.
    Retorna uma string formatada em JSON estruturado para o prompt da LLM.
    """
    gift_data: Dict[str, Any] = {}
    
    # 1. Limpeza e higienização básica do DataFrame
    # Converte colunas textuais para string e limpa espaços
    for col in df.columns:
        if df[col].dtype == 'object':
            df[col] = df[col].astype(str).str.strip()
            
    # 2. Identificação de colunas
    # Procura colunas numéricas (ignora colunas de identificadores como ID ou códigos/anos puros)
    num_cols = []
    cat_cols = []
    
    for col in df.columns:
        # Colunas com números puros
        if pd.api.types.is_numeric_dtype(df[col]):
            # Ignora colunas que parecem IDs, CNPJs, CPFs ou Anos
            col_lower = col.lower()
            if any(kw in col_lower for kw in ['id', 'cnpj', 'cpf', 'codigo', 'cod', 'ano', 'sequencial', 'numero']):
                cat_cols.append(col) # Trata como categoria se for ID/Ano
            else:
                num_cols.append(col)
        else:
            cat_cols.append(col)
            
    # Caso não tenhamos colunas numéricas isoladas, tenta converter strings numéricas
    if not num_cols:
        for col in cat_cols[:]: # Cria cópia para iterar
            # Tenta ver se a coluna contém valores financeiros ou numéricos formatados em PT-BR
            # Ex: "R$ 1.500,00" ou "1.250,50"
            sample = df[col].dropna().head(5)
            if not sample.empty:
                # Remove R$, espaços, pontos de milhares e converte vírgula decimal para ponto
                try:
                    cleaned_sample = sample.astype(str).str.replace(r'[R$\s\.]', '', regex=True).str.replace(',', '.', regex=False)
                    pd.to_numeric(cleaned_sample) # Valida se converte
                    
                    # Se converteu, aplica na coluna inteira do DataFrame
                    df[col + '_num'] = pd.to_numeric(
                        df[col].astype(str).str.replace(r'[R$\s\.]', '', regex=True).str.replace(',', '.', regex=False),
                        errors='coerce'
                    )
                    num_cols.append(col + '_num')
                except Exception:
                    pass

    # 3. Estatísticas Gerais (Somas, Médias e Contagens Totais)
    gift_data["estatisticas_gerais"] = {
        "total_registros": int(len(df))
    }
    
    totais = {}
    medias = {}
    for col in num_cols:
        sum_val = df[col].sum()
        mean_val = df[col].mean()
        # Formata para evitar problemas de float no JSON
        totais[col] = float(sum_val) if not pd.isna(sum_val) else 0.0
        medias[col] = float(mean_val) if not pd.isna(mean_val) else 0.0
        
    gift_data["estatisticas_gerais"]["somas_totais"] = totais
    gift_data["estatisticas_gerais"]["medias_totais"] = medias

    # 4. Agrupamentos (Somas/Contagens por Categorias Léxicas)
    # Busca colunas que parecem representar entidades de agrupamento (Secretaria, Orgao, Acao, Mes, Categoria)
    agrupamentos = {}
    keywords_agrupamento = ['secretaria', 'orgao', 'órgão', 'categoria', 'funcao', 'função', 'acao', 'ação', 'departamento', 'mes', 'mês', 'tipo', 'fonte']
    
    target_cat_cols = []
    # Prioriza colunas que combinem com nossas palavras-chave
    for col in cat_cols:
        col_lower = col.lower()
        if any(kw in col_lower for kw in keywords_agrupamento):
            target_cat_cols.append(col)
            
    # Se não achar por palavra-chave, pega as primeiras 3 categóricas que tenham entre 2 e 15 valores distintos
    if not target_cat_cols:
        for col in cat_cols:
            n_unique = df[col].nunique()
            if 1 < n_unique <= 15:
                target_cat_cols.append(col)
                if len(target_cat_cols) >= 3:
                    break

    # Realiza agrupamentos para as colunas selecionadas
    # Limitamos os agrupamentos às principais categóricas para evitar JSON inflado
    for cat_col in target_cat_cols[:3]:
        # Para evitar JSON inflado no prompt da LLM, limitamos a no máximo 25 categorias por agrupamento
        n_unique = df[cat_col].nunique()
        df_temp = df.copy()
        
        if n_unique > 25:
            # Seleciona as 25 maiores categorias em registros
            top_cats = df[cat_col].value_counts().head(25).index
            # Qualquer categoria fora do Top 25 é mapeada para "Outros (Consolidado)"
            df_temp[cat_col] = df_temp[cat_col].apply(lambda x: x if x in top_cats else "Outros (Consolidado)")
            
        group_summary = {}
        for name, group in df_temp.groupby(cat_col):
            key_name = str(name)
            group_summary[key_name] = {
                "contagem": int(len(group))
            }
            # Adiciona as somas das colunas numéricas no grupo correspondente
            group_sums = {}
            for num_col in num_cols:
                g_sum = group[num_col].sum()
                group_sums[num_col] = float(g_sum) if not pd.isna(g_sum) else 0.0
            group_summary[key_name]["somas"] = group_sums
            
        agrupamentos[cat_col] = group_summary

    gift_data["agrupamentos_categoria"] = agrupamentos

    # Retorna como string JSON com indentação amigável
    return json.dumps(gift_data, indent=2, ensure_ascii=False)
