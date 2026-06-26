import os
from dotenv import load_dotenv
from utils.parser import parse_document
from utils.llm_client import generate_dashboard_data

load_dotenv()

def diagnose():
    docx_path = "/Users/augustosouza/cursor/gov-houer/Apontamentos Audiencias Assembleia Fiscaliza.docx"
    print("=== DIAGNÓSTICO DO BUG ===")
    
    if not os.path.exists(docx_path):
        print(f"Erro: O arquivo não foi encontrado em {docx_path}")
        return
        
    print(f"1. Lendo arquivo Word: {docx_path}")
    try:
        text = parse_document(docx_path, "Apontamentos Audiencias Assembleia Fiscaliza.docx")
        print(f"-> Sucesso! Caracteres extraídos: {len(text)}")
        print("-> Primeiros 300 caracteres:")
        print(text[:300])
        print("\n-> Últimos 300 caracteres:")
        print(text[-300:])
    except Exception as e:
        print(f"-> Erro ao ler documento: {str(e)}")
        return
        
    print("\n2. Chamando Gemini 2.5 Flash para processar o texto...")
    try:
        dashboard_json = generate_dashboard_data(text, "null")
        print("-> Sucesso! Resposta obtida da LLM:")
        print(dashboard_json)
    except Exception as e:
        print(f"-> Erro na chamada à LLM: {str(e)}")
        return

if __name__ == "__main__":
    diagnose()
