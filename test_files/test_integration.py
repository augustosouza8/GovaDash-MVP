import os
from dotenv import load_dotenv
from utils.parser import parse_spreadsheet
from utils.math_gift import generate_math_gift
from utils.llm_client import generate_dashboard_data
from utils.vercel_deployer import deploy_dashboard_to_vercel

# Carrega chaves do .env local
load_dotenv()

def test_full_pipeline_integration():
    print("=== TESTANDO PIPELINE DE INTEGRAÇÃO COMPLETO ===")
    
    # Resolvendo caminhos
    test_dir = os.path.dirname(__file__)
    csv_path = os.path.join(test_dir, "despesas_simples.csv")
    template_path = os.path.join(test_dir, "..", "templates", "dashboard_template.html")
    
    print("\n[1/5] Lendo dados de planilha local...")
    df = parse_spreadsheet(csv_path, "despesas_simples.csv")
    print(f"-> Planilha lida com {df.shape[0]} linhas.")
    
    print("\n[2/5] Calculando brinde orçamentário...")
    gift = generate_math_gift(df)
    print("-> Brinde orçamentário gerado com sucesso.")
    
    print("\n[3/5] Chamando API do Gemini 2.5 Flash (Structured Output)...")
    raw_text = df.head(100).to_csv(index=False)
    dashboard_json = generate_dashboard_data(raw_text, gift)
    print("-> Resposta JSON da LLM obtida:")
    print(dashboard_json)
    
    print("\n[4/5] Injetando JSON no template do Dashboard...")
    with open(template_path, "r", encoding="utf-8") as f:
        html_template = f.read()
    final_html = html_template.replace("/*DASHBOARD_JSON_PLACEHOLDER*/", dashboard_json, 1)
    print("-> HTML montado.")
    
    print("\n[5/5] Realizando deploy automático na API da Vercel...")
    deploy_url = deploy_dashboard_to_vercel(final_html)
    print(f"\n🚀 SUCESSO ABSOLUTO! Dashboard publicado em: {deploy_url}")

if __name__ == "__main__":
    test_full_pipeline_integration()
