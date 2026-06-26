import os
import csv
import random
from datetime import datetime, timedelta
import docx

def generate_csv_data(filepath: str, num_rows: int = 100):
    """Gera um arquivo CSV simulando 100 linhas de despesas municipais."""
    secretarias = ["Saúde", "Educação", "Infraestrutura", "Segurança", "Administração", "Cultura", "Esporte"]
    itens = [
        "Aquisição de Insumos Hospitalares", "Manutenção de Escolas Municipais", "Pavimentação Asfáltica", 
        "Combustível de Viaturas", "Locação de Computadores", "Material de Escritório", 
        "Serviços de Limpeza Urbana", "Contratação de Shows Culturais", "Aquisição de Merenda Escolar",
        "Reforma de Posto de Saúde", "Serviços de Segurança Privada", "Manutenção de Iluminação Pública"
    ]
    
    headers = ["Data", "Secretaria", "Item_Despesa", "Valor_R$"]
    
    start_date = datetime(2026, 1, 1)
    
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        
        for _ in range(num_rows):
            date_val = (start_date + timedelta(days=random.randint(0, 150))).strftime("%Y-%m-%d")
            sec = random.choice(secretarias)
            item = random.choice(itens)
            # Valor entre R$ 500,00 e R$ 150.000,00
            val = round(random.uniform(500.0, 150000.0), 2)
            
            writer.writerow([date_val, sec, item, val])
            
    print(f"CSV de teste gerado com sucesso em: {filepath} ({num_rows} linhas)")

def generate_docx_data(filepath: str):
    """Gera um arquivo DOCX de 2 páginas simulando um relatório de gestão pública."""
    doc = docx.Document()
    
    # Título Principal
    doc.add_heading("Prefeitura Municipal de GovaCity", level=0)
    doc.add_heading("Relatório Consolidado de Gestão do 1º Semestre (2026)", level=1)
    
    # Metadados e Introdução
    p_intro = doc.add_paragraph()
    p_intro.add_run("Este documento apresenta as ações de gestão orçamentária e execução de políticas públicas ").bold = True
    p_intro.add_run("conduzidas pelo gabinete do Prefeito e assessorias técnicas municipais durante o primeiro semestre de 2026. ")
    p_intro.add_run("A análise visa dar transparência aos atos da administração e subsidiar o planejamento governamental subsequente.")
    
    # Seção 1
    doc.add_heading("1. Desempenho e Metas Orçamentárias", level=2)
    doc.add_paragraph(
        "A receita total estimada para o exercício corrente foi executada dentro das previsões da LDO (Lei de Diretrizes Orçamentárias). "
        "Observou-se uma arrecadação tributária própria de R$ 12.450.000,00 proveniente do IPTU e ISS. "
        "As transferências da União totalizaram R$ 8.900.000,00 destinadas majoritariamente aos fundos de saúde e assistência social."
    )
    
    # Tabela orçamentária simples
    table = doc.add_table(rows=1, cols=3)
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = "Área de Atuação"
    hdr_cells[1].text = "Recurso Previsto (R$)"
    hdr_cells[2].text = "Recurso Empenhado (R$)"
    
    data_table = [
        ("Saúde", "8.500.000,00", "7.920.000,00"),
        ("Educação", "9.200.000,00", "8.450.000,00"),
        ("Infraestrutura", "5.100.000,00", "3.200.000,00"),
        ("Segurança", "1.800.000,00", "1.650.000,00")
    ]
    
    for area, prev, emp in data_table:
        row_cells = table.add_row().cells
        row_cells[0].text = area
        row_cells[1].text = prev
        row_cells[2].text = emp

    # Adiciona quebra de página para forçar o documento a ter 2 páginas reais
    doc.add_page_break()
    
    # Seção 2
    doc.add_heading("2. Análise Crítica dos Resultados e Gargalos", level=2)
    doc.add_paragraph(
        "A pasta de Infraestrutura obteve o menor percentual de empenho e liquidação devido a entraves burocráticos nos processos licitatórios "
        "de pavimentação de vias públicas periféricas. Por outro lado, a Educação e Saúde atingiram níveis elevados de liquidação orçamentária, "
        "concluindo com êxito a contratação temporária de professores e a compra de medicamentos de alta necessidade na rede municipal."
    )
    
    doc.add_paragraph(
        "Conclusão e Recomendações: Recomenda-se a readequação dos cronogramas de licitação de obras para o segundo semestre e o reforço "
        "no atendimento das prioridades de saneamento básico básico, minimizando os impactos do período chuvoso na região metropolitana."
    )
    
    doc.save(filepath)
    print(f"DOCX de teste gerado com sucesso em: {filepath} (Simulação de 2 páginas)")

if __name__ == "__main__":
    test_dir = os.path.dirname(__file__)
    generate_csv_data(os.path.join(test_dir, "despesas_simples.csv"))
    generate_docx_data(os.path.join(test_dir, "relatorio_gestao.docx"))
