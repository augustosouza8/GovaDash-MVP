import os
from dotenv import load_dotenv
from utils.parser import parse_document
from utils.llm_client import generate_dashboard_data
from utils.vercel_deployer import deploy_dashboard_to_vercel

load_dotenv()

def run_user_test():
    docx_path = "/Users/augustosouza/cursor/gov-houer/Apontamentos Audiencias Assembleia Fiscaliza.docx"
    template_path = "/Users/augustosouza/cursor/gov-houer/templates/dashboard_template.html"
    output_html_path = "/Users/augustosouza/cursor/gov-houer/test_files/user_dashboard.html"
    
    print("=== TESTANDO PROCESSO COM DOCUMENTO DO USUÁRIO ===")
    
    print("1. Extraindo texto...")
    text = parse_document(docx_path, "Apontamentos Audiencias Assembleia Fiscaliza.docx")
    print(f"-> Texto extraído: {len(text)} caracteres.")
    
    print("\n2. Chamando Gemini...")
    dashboard_json = generate_dashboard_data(text, "null")
    print("-> JSON obtido da LLM:")
    print(dashboard_json)
    
    print("\n3. Mesclando com o template...")
    with open(template_path, "r", encoding="utf-8") as f:
        html_template = f.read()
        
    final_html = html_template.replace("/*DASHBOARD_JSON_PLACEHOLDER*/", dashboard_json, 1)
    
    # Salva o arquivo localmente para inspecionarmos
    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(final_html)
    print(f"-> HTML salvo localmente em: {output_html_path}")
    
    print("\n4. Fazendo deploy na Vercel...")
    try:
        deploy_url = deploy_dashboard_to_vercel(final_html)
        print(f"-> Deploy concluído! URL: {deploy_url}")
    except Exception as e:
        print(f"-> Erro no deploy: {str(e)}")

if __name__ == "__main__":
    run_user_test()
