import os
from dotenv import load_dotenv
from utils.parser import parse_spreadsheet
from utils.llm_client import generate_dashboard_data
from utils.vercel_deployer import deploy_dashboard_to_vercel

# Carrega chaves do .env local
load_dotenv()

def test_no_gift_pipeline_integration():
    print("=== TESTANDO PIPELINE DE INTEGRAÇÃO SEM BRINDE (SEM LIMITES) ===")
    
    # Resolvendo caminhos
    test_dir = os.path.dirname(__file__)
    csv_path = os.path.join(test_dir, "despesas_grandes.csv")
    template_path = os.path.join(test_dir, "..", "templates", "dashboard_template.html")
    
    print("\n[1/4] Lendo dados da planilha grande (ignore_limits=True)...")
    # despesas_grandes.csv excede os limites normais (tem mais de 1000 linhas)
    df = parse_spreadsheet(csv_path, "despesas_grandes.csv", ignore_limits=True)
    print(f"-> Planilha lida com {df.shape[0]} linhas e {df.shape[1]} colunas.")
    
    print("\n[2/4] Chamando API do Gemini 2.5 Flash sem brinde matemático (math_gift='null')...")
    # Amostra das primeiras 100 linhas em CSV para a LLM
    raw_text = df.head(100).to_csv(index=False)
    dashboard_json = generate_dashboard_data(raw_text, "null")
    print("-> Resposta JSON da LLM obtida:")
    print(dashboard_json)
    
    print("\n[3/4] Injetando JSON no template do Dashboard...")
    with open(template_path, "r", encoding="utf-8") as f:
        html_template = f.read()
    final_html = html_template.replace("/*DASHBOARD_JSON_PLACEHOLDER*/", dashboard_json, 1)
    print("-> HTML montado.")
    
    print("\n[4/4] Realizando deploy automático na API da Vercel...")
    try:
        deploy_url = deploy_dashboard_to_vercel(final_html)
        print(f"\n🚀 SUCESSO! Dashboard publicado em: {deploy_url}")
    except Exception as e:
        print(f"\n❌ Falha no deploy: {str(e)}")
        # Salva localmente para verificação
        output_html = os.path.join(test_dir, "no_gift_dashboard.html")
        with open(output_html, "w", encoding="utf-8") as f:
            f.write(final_html)
        print(f"-> HTML salvo localmente em: {output_html}")

if __name__ == "__main__":
    test_no_gift_pipeline_integration()
