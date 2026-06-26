import os
import json
from dotenv import load_dotenv
from utils.parser import parse_spreadsheet
from utils.llm_client import generate_dashboard_data
from utils.vercel_deployer import deploy_dashboard_to_vercel

# Carrega chaves do .env local
load_dotenv()

def test_free_mode_with_user_sheet():
    print("=== TESTANDO PIPELINE MODO LIVRE COM A PLANILHA REAL DO USUÁRIO ===")
    
    # Arquivo fornecido pelo usuário
    excel_path = "/Users/augustosouza/cursor/gov-houer/serie_historica_abr26.xlsx"
    template_path = os.path.join(os.path.dirname(__file__), "..", "templates", "dashboard_template.html")
    
    if not os.path.exists(excel_path):
        print(f"❌ Erro: O arquivo {excel_path} não foi encontrado na pasta raiz.")
        return
        
    print("\n[1/4] Carregando e higienizando planilha real...")
    df = parse_spreadsheet(excel_path, "serie_historica_abr26.xlsx", ignore_limits=True)
    df_clean = df.dropna(how='all').dropna(axis=1, how='all')
    print(f"-> Planilha carregada: {df.shape[0]} linhas, {df.shape[1]} colunas.")
    print(f"-> Planilha higienizada (sem nulos): {df_clean.shape[0]} linhas, {df_clean.shape[1]} colunas.")
    
    print("\n[2/4] Preparando amostragem representativa uniforme (limite de 600.000 caracteres)...")
    num_cols = df_clean.shape[1]
    num_rows = df_clean.shape[0]
    chars_per_row = num_cols * 25
    max_safe_rows = max(10, min(100, 600000 // chars_per_row))
    
    if num_rows > max_safe_rows:
        step = num_rows // max_safe_rows
        df_sample = df_clean.iloc[::step].head(max_safe_rows)
        raw_text = df_sample.to_csv(index=False)
        raw_text += f"\n\n--- NOTA DE AMOSTRAGEM ---\nA planilha original possui {num_rows} linhas e {num_cols} colunas.\nEsta amostra contém {max_safe_rows} linhas distribuídas uniformemente para representar o arquivo completo."
    else:
        raw_text = df_clean.to_csv(index=False)
        
    print(f"-> Tamanho da amostra enviada: {len(raw_text)} caracteres ({df_clean.shape[1]} colunas, {max_safe_rows if num_rows > max_safe_rows else num_rows} linhas).")
    
    # A chamada omitirá calculos_previos_python e limitará as labels dos gráficos a no máximo 15-20 pontos
    dashboard_json = generate_dashboard_data(
        raw_data=raw_text,
        math_gift="null",
        ignore_component_limits=True
    )
    
    print("\n-> Resposta JSON da LLM obtida:")
    print(dashboard_json)
    
    # Valida componentes gerados
    try:
        data = json.loads(dashboard_json)
        components = data.get("components", [])
        kpis = [c for c in components if c.get("tipo") == "kpi"]
        charts = [c for c in components if c.get("tipo") in ["grafico_barras", "grafico_linhas", "grafico_pizza"]]
        insights = [c for c in components if c.get("tipo") == "texto_insight"]
        print(f"\n📊 Resumo de Componentes Gerados:")
        print(f"   - KPIs: {len(kpis)} (limite 10)")
        print(f"   - Gráficos: {len(charts)} (limite 8)")
        print(f"   - Insights: {len(insights)} (limite 6)")
        print(f"   - Total: {len(components)}")
    except Exception as e:
        print(f"⚠️ Erro ao decodificar JSON gerado: {str(e)}")

    print("\n[3/4] Injetando JSON no template do Dashboard...")
    with open(template_path, "r", encoding="utf-8") as f:
        html_template = f.read()
    final_html = html_template.replace("/*DASHBOARD_JSON_PLACEHOLDER*/", dashboard_json, 1)
    print("-> HTML montado.")
    
    print("\n[4/4] Realizando deploy automático na API da Vercel...")
    try:
        deploy_url = deploy_dashboard_to_vercel(final_html)
        print(f"\n🚀 SUCESSO ABSOLUTO! Dashboard publicado e funcional em: {deploy_url}")
    except Exception as e:
        print(f"\n❌ Falha no deploy: {str(e)}")

if __name__ == "__main__":
    test_free_mode_with_user_sheet()
