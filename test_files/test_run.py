import os
from utils.parser import parse_spreadsheet, parse_document
from utils.math_gift import generate_math_gift

def test_pipeline():
    test_dir = os.path.dirname(__file__)
    csv_path = os.path.join(test_dir, "despesas_simples.csv")
    docx_path = os.path.join(test_dir, "relatorio_gestao.docx")
    
    print("=== 1. Testando Parser de Planilhas ===")
    df = parse_spreadsheet(csv_path, "despesas_simples.csv")
    print(f"Planilha lida. Shape: {df.shape}")
    print(f"Colunas: {list(df.columns)}")
    print(df.head(3))
    
    print("\n=== 2. Testando Brinde Matemático ===")
    gift = generate_math_gift(df)
    print("Brinde Matemático Gerado:")
    print(gift[:600] + "\n... [truncado] ...")
    
    print("\n=== 3. Testando Parser de Word (DOCX) ===")
    text = parse_document(docx_path, "relatorio_gestao.docx")
    print(f"Texto lido. Caracteres: {len(text)}")
    print("Início do texto:")
    print(text[:400] + "\n...")

if __name__ == "__main__":
    test_pipeline()
