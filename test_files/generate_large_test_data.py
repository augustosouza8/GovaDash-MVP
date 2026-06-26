import os
import csv
import random
from datetime import datetime, timedelta
from utils.parser import parse_spreadsheet
from utils.math_gift import generate_math_gift
from utils.llm_client import generate_dashboard_data
from utils.vercel_deployer import deploy_dashboard_to_vercel

def generate_large_csv_and_test():
    test_dir = os.path.dirname(__file__)
    csv_path = os.path.join(test_dir, "despesas_grandes.csv")
    template_path = os.path.join(test_dir, "..", "templates", "dashboard_template.html")
    output_html_path = os.path.join(test_dir, "large_dashboard.html")
    
    print("=== 1. GERANDO PLANILHA DE TESTE GIGANTE (1.500 LINHAS) ===")
    # 1.500 linhas ultrapassa o limite MVP de 1.000
    num_rows = 1500
    secretarias = [f"Secretaria_{i}" for i in range(1, 40)] # 40 categorias para testar o cap dinâmico de 25 categorias do brinde!
    itens = [
        "Insumos Médicos", "Manutenção Física", "Asfaltamento Rural", "Combustível Frota", 
        "Aluguel Servidores", "Material Escolar", "Serviços Terceirizados", "Eventos Culturais",
        "Alimentação Escolar", "Equipamentos Hospitalares", "Segurança Ativa", "Iluminação LED"
    ]
    
    headers = ["Data", "Secretaria", "Item_Despesa", "Valor_R$"]
    start_date = datetime(2026, 1, 1)
    
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        for _ in range(num_rows):
            date_val = (start_date + timedelta(days=random.randint(0, 150))).strftime("%Y-%m-%d")
            sec = random.choice(secretarias)
            item = random.choice(itens)
            val = round(random.uniform(100.0, 50000.0), 2)
            writer.writerow([date_val, sec, item, val])
            
    print(f"-> Planilha gerada com {num_rows} linhas em: {csv_path}")
    
    print("\n=== 2. TESTANDO PARSE E VALIDAÇÃO DA PLANILHA GIGANTE ===")
    # 2.1. Testar se o parsing com ignore_limits=False rejeita
    try:
        parse_spreadsheet(csv_path, "despesas_grandes.csv", ignore_limits=False)
        print("❌ ERRO: O parser não rejeitou a planilha gigante no modo MVP!")
    except Exception as e:
        print(f"-> Sucesso! O modo MVP rejeitou corretamente: {str(e)}")
        
    # 2.2. Testar se o parsing com ignore_limits=True aceita
    try:
        df = parse_spreadsheet(csv_path, "despesas_grandes.csv", ignore_limits=True)
        print(f"-> Sucesso! O modo Avançado aceitou e leu {df.shape[0]} linhas.")
    except Exception as e:
        print(f"❌ ERRO: O parser rejeitou no modo Avançado: {str(e)}")
        return
        
    print("\n=== 3. TESTANDO BRINDE MATEMÁTICO (CAP DINÂMICO DE 25 CATEGORIAS) ===")
    gift_json_str = generate_math_gift(df)
    gift_data = json_loads_safe(gift_json_str)
    
    # Verifica se os agrupamentos estão presentes e limitados a 25 + Outros
    if gift_data and "agrupamentos_categoria" in gift_data:
        for cat_col, summary in gift_data["agrupamentos_categoria"].items():
            print(f"-> Coluna '{cat_col}': Gerou {len(summary)} grupos no brinde.")
            print(f"-> Tem 'Outros (Consolidado)'? {'Sim' if 'Outros (Consolidado)' in summary else 'Não'}")
            
    print("\n=== 4. TESTANDO INTEGRAÇÃO DO PIPELINE COMPLETO AVANÇADO ===")
    # Chamada Gemini com fallback
    raw_text = df.head(100).to_csv(index=False)
    try:
        print("-> Chamando Gemini...")
        dashboard_json = generate_dashboard_data(raw_text, gift_json_str)
        
        # Mescla com template e faz deploy
        with open(template_path, "r", encoding="utf-8") as f:
            html_template = f.read()
        final_html = html_template.replace("/*DASHBOARD_JSON_PLACEHOLDER*/", dashboard_json, 1)
        
        with open(output_html_path, "w", encoding="utf-8") as f:
            f.write(final_html)
            
        print("-> Realizando deploy de teste avançado na Vercel...")
        deploy_url = deploy_dashboard_to_vercel(final_html)
        print(f"🚀 SUCESSO! Dashboard Avançado publicado em: {deploy_url}")
    except Exception as e:
        print(f"⚠️ Chamada Gemini / Deploy falhou (Cotas ou chaves): {str(e)}")

def json_loads_safe(s):
    import json
    try:
        return json.loads(s)
    except Exception:
        return None

if __name__ == "__main__":
    generate_large_csv_and_test()
