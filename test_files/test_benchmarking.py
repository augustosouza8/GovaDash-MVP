import os
from utils.parser import parse_spreadsheet
from utils.math_gift import generate_math_gift
from dotenv import load_dotenv

load_dotenv()

def test_user_file():
    file_path = "/Users/augustosouza/cursor/gov-houer/benchmarking-houer.xlsx"
    print("=== TESTANDO ARQUIVO DE BENCHMARKING DO USUÁRIO ===")
    
    if not os.path.exists(file_path):
        print(f"Erro: Arquivo não encontrado em {file_path}")
        return
        
    print("\n1. Parsing da planilha no modo Avançado (ignore_limits=True)...")
    try:
        df = parse_spreadsheet(file_path, "benchmarking-houer.xlsx", ignore_limits=True)
        print(f"-> Sucesso! Planilha lida com {df.shape[0]} linhas e {df.shape[1]} colunas.")
        print(f"-> Primeiras colunas: {list(df.columns)}")
        print(df.head(2))
    except Exception as e:
        print(f"❌ Erro no parser: {str(e)}")
        return
        
    print("\n2. Gerando Brinde Matemático...")
    try:
        gift = generate_math_gift(df)
        print("-> Sucesso! Brinde matemático gerado:")
        print(gift[:800] + "\n... [truncado] ...")
    except Exception as e:
        print(f"❌ Erro no brinde matemático: {str(e)}")

if __name__ == "__main__":
    test_user_file()
