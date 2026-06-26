import os
import pandas as pd
import pdfplumber
import docx

class FileValidationError(Exception):
    """Exceção customizada para erros de validação e limites de upload."""
    pass

def parse_document(file_path: str, file_name: str, ignore_limits: bool = False) -> str:
    """
    Roteador de parsing para documentos textuais (PDF e DOCX).
    Retorna o texto extraído limpo.
    """
    ext = os.path.splitext(file_name)[1].lower()
    
    if ext == '.pdf':
        return _parse_pdf(file_path, ignore_limits)
    elif ext in ['.docx', '.doc']:
        return _parse_docx(file_path, ignore_limits)
    else:
        raise FileValidationError(f"Formato de documento não suportado: {ext}")

def parse_spreadsheet(file_path: str, file_name: str, ignore_limits: bool = False) -> pd.DataFrame:
    """
    Roteador de parsing para planilhas (CSV, XLS, XLSX).
    Lê, consolida abas e valida limites.
    Retorna um Pandas DataFrame único consolidado.
    """
    ext = os.path.splitext(file_name)[1].lower()
    
    if ext == '.csv':
        try:
            # Tenta ler com separador padrão
            df = pd.read_csv(file_path)
        except Exception:
            # Caso falhe, tenta com ponto e vírgula
            df = pd.read_csv(file_path, sep=';')
        
        _validate_spreadsheet_limits(df, ignore_limits)
        return df
        
    elif ext in ['.xls', '.xlsx']:
        # sheet_name=None lê todas as abas como dicionário {nome_aba: DataFrame}
        sheets = pd.read_excel(file_path, sheet_name=None)
        
        if not sheets:
            raise FileValidationError("O arquivo Excel está vazio ou não pôde ser lido.")
        
        consolidated_dfs = []
        total_rows = 0
        
        for sheet_name, df in sheets.items():
            # Remove linhas e colunas totalmente vazias
            df = df.dropna(how='all').dropna(axis=1, how='all')
            if df.empty:
                continue
                
            total_rows += len(df)
            
            # Validações condicionais de limites parciais
            if not ignore_limits:
                if total_rows > 1000:
                    raise FileValidationError("O arquivo ultrapassa o limite máximo acumulado de 1.000 linhas.")
                if len(df.columns) > 15:
                    raise FileValidationError(f"A aba '{sheet_name}' ultrapassa o limite máximo de 15 colunas.")
                
            consolidated_dfs.append(df)
            
        if not consolidated_dfs:
            raise FileValidationError("Nenhuma aba com dados válidos foi encontrada no Excel.")
            
        # Consolidação das abas: concatena as tabelas
        try:
            consolidated_df = pd.concat(consolidated_dfs, ignore_index=True)
        except Exception as e:
            raise FileValidationError(f"Erro ao consolidar as abas do Excel: {str(e)}")
            
        _validate_spreadsheet_limits(consolidated_df, ignore_limits)
        return consolidated_df
        
    else:
        raise FileValidationError(f"Formato de planilha não suportado: {ext}")

def _validate_spreadsheet_limits(df: pd.DataFrame, ignore_limits: bool = False):
    """Aplica limites de 1000 linhas e 15 colunas se ignore_limits for False."""
    rows, cols = df.shape
    if rows == 0:
        raise FileValidationError("A planilha está vazia.")
        
    if not ignore_limits:
        if rows > 1000:
            raise FileValidationError(f"A planilha possui {rows} linhas, excedendo o limite máximo de 1.000 linhas.")
        if cols > 15:
            raise FileValidationError(f"A planilha possui {cols} colunas, excedendo o limite máximo de 15 colunas.")

def _parse_pdf(file_path: str, ignore_limits: bool = False) -> str:
    """Extrai texto selecionável de um PDF."""
    text_content = []
    total_chars = 0
    
    with pdfplumber.open(file_path) as pdf:
        # Limite de 20 páginas se ignore_limits for False
        if not ignore_limits and len(pdf.pages) > 20:
            raise FileValidationError(f"O documento possui {len(pdf.pages)} páginas, excedendo o limite máximo de 20 páginas.")
            
        for page_num, page in enumerate(pdf.pages, start=1):
            text = page.extract_text()
            if text:
                text_content.append(text)
                total_chars += len(text)
                
                # Validação de caracteres aproximada (40k)
                if not ignore_limits and total_chars > 40000:
                    raise FileValidationError("O documento ultrapassou o limite aproximado de 40.000 caracteres. Por favor, fracione o arquivo.")
            
    full_text = "\n".join(text_content).strip()
    
    if not full_text:
        raise FileValidationError("Não foi possível extrair texto selecionável deste PDF. Arquivos escaneados (sem OCR) não são suportados.")
        
    return full_text

def _parse_docx(file_path: str, ignore_limits: bool = False) -> str:
    """Extrai texto de um documento do Word (.docx)."""
    try:
        doc = docx.Document(file_path)
    except Exception as e:
        raise FileValidationError(f"Erro ao abrir arquivo Word: {str(e)}")
        
    text_content = []
    total_chars = 0
    
    # Extrai parágrafos ordinários
    for para in doc.paragraphs:
        text = para.text.strip()
        if text:
            text_content.append(text)
            total_chars += len(text)
            if not ignore_limits and total_chars > 40000:
                raise FileValidationError("O documento ultrapassou o limite aproximado de 40.000 caracteres. Por favor, fracione o arquivo.")
                
    # Extrai texto de tabelas dentro do Word
    for table in doc.tables:
        for row in table.rows:
            row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_text:
                joined_row = " | ".join(row_text)
                text_content.append(joined_row)
                total_chars += len(joined_row)
                if not ignore_limits and total_chars > 40000:
                    raise FileValidationError("O documento ultrapassou o limite aproximado de 40.000 caracteres. Por favor, fracione o arquivo.")
                    
    full_text = "\n".join(text_content).strip()
    
    if not full_text:
        raise FileValidationError("O arquivo Word está vazio ou não possui texto estruturado legível.")
        
    return full_text
