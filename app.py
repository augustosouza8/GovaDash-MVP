import os
import shutil
import streamlit as st
from dotenv import load_dotenv

import importlib
import utils.parser
import utils.math_gift
import utils.llm_client
import utils.vercel_deployer

# Força o recarregamento dos módulos locais para evitar cache de memória do Python no Streamlit de longa duração
importlib.reload(utils.parser)
importlib.reload(utils.math_gift)
importlib.reload(utils.llm_client)
importlib.reload(utils.vercel_deployer)

from utils.parser import parse_document, parse_spreadsheet, FileValidationError
from utils.math_gift import generate_math_gift
from utils.llm_client import generate_dashboard_data
from utils.vercel_deployer import deploy_dashboard_to_vercel, VercelDeployError

# Carrega variáveis de ambiente
load_dotenv()

# Configuração da página Streamlit com identidade institucional sóbria
st.set_page_config(
    page_title="GovaDash - Portal de Prototipação",
    page_icon="🏛️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# Estilização CSS adicional para refinamento visual premium
st.markdown("""
<style>
    .main {
        background-color: #f8fafc;
    }
    .stAlert {
        border-radius: 12px;
    }
    .stButton>button {
        background-color: #0f172a;
        color: #ffffff;
        border-radius: 8px;
        border: none;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: background-color 0.2s;
        width: 100%;
    }
    .stButton>button:hover {
        background-color: #1e293b;
        color: #ffffff;
    }
    .disclaimer-box {
        background-color: #fef2f2;
        border-left: 4px solid #ef4444;
        padding: 1.25rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
        font-size: 0.875rem;
        color: #991b1b;
        line-height: 1.5;
    }
    .info-box-adv {
        background-color: #fffbeb;
        border-left: 4px solid #f59e0b;
        padding: 1.25rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
        font-size: 0.875rem;
        color: #92400e;
        line-height: 1.5;
    }
    .info-box-adv-no-gift {
        background-color: #f0f9ff;
        border-left: 4px solid #0ea5e9;
        padding: 1.25rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
        font-size: 0.875rem;
        color: #075985;
        line-height: 1.5;
    }
    .info-box-adv-free {
        background-color: #faf5ff;
        border-left: 4px solid #a855f7;
        padding: 1.25rem;
        border-radius: 8px;
        margin-bottom: 1.5rem;
        font-size: 0.875rem;
        color: #6b21a8;
        line-height: 1.5;
    }
</style>
""", unsafe_allow_html=True)

# Diretório temporário para uploads
TEMP_DIR = os.path.join(os.path.dirname(__file__), "temp_uploads")
os.makedirs(TEMP_DIR, exist_ok=True)

def run_pipeline(uploaded_file, ignore_limits: bool, send_math_gift: bool = True, ignore_component_limits: bool = False):
    """Executa o pipeline técnico completo de processamento de arquivos."""
    file_name = uploaded_file.name
    
    # Exibe status de progresso das etapas
    progress_status = st.status("Processando dados...", expanded=True)
    
    # Caminho físico temporário
    temp_file_path = os.path.join(TEMP_DIR, file_name)
    
    try:
        # Salva o arquivo temporário localmente
        with open(temp_file_path, "wb") as f:
            shutil.copyfileobj(uploaded_file, f)
        
        # --- PASSO 1: Leitura e Validação ---
        progress_status.write("🔍 Analisando e validando limites do arquivo...")
        
        is_spreadsheet = os.path.splitext(file_name)[1].lower() in ['.csv', '.xls', '.xlsx']
        raw_text = ""
        math_gift_json = "null"
        
        if is_spreadsheet:
            df = parse_spreadsheet(temp_file_path, file_name, ignore_limits=ignore_limits)
            progress_status.write(f"📊 Planilha carregada com sucesso ({df.shape[0]} linhas, {df.shape[1]} colunas).")
            
            # --- PASSO 2: Brinde Matemático (Pandas) ---
            if send_math_gift:
                progress_status.write("🧮 Calculando brinde matemático preliminar...")
                math_gift_json = generate_math_gift(df)
            else:
                progress_status.write("⚡ Ignorando brinde matemático (análise baseada em dados brutos)...")
                math_gift_json = "null"
            
            # Se for Entrada Livre (sem limite de componentes), envia a planilha de forma limpa com amostragem uniforme espaçada dinâmica
            if ignore_component_limits:
                progress_status.write("🧹 Higienizando e aplicando amostragem representativa uniforme...")
                df_clean = df.dropna(how='all').dropna(axis=1, how='all')
                
                num_cols = df_clean.shape[1]
                num_rows = df_clean.shape[0]
                
                # Estimamos cerca de 25 caracteres por célula. 
                # Calculamos o número de linhas seguro para ficar abaixo de 600.000 caracteres (~150.000 tokens)
                chars_per_row = num_cols * 25
                max_safe_rows = max(10, min(100, 600000 // chars_per_row))
                
                if num_rows > max_safe_rows:
                    # Fatiamento uniforme para pegar dados do início, meio e fim
                    step = num_rows // max_safe_rows
                    df_sample = df_clean.iloc[::step].head(max_safe_rows)
                    raw_text = df_sample.to_csv(index=False)
                    raw_text += f"\n\n--- NOTA DE AMOSTRAGEM ---\nA planilha original possui {num_rows} linhas e {num_cols} colunas.\nEsta amostra contém {max_safe_rows} linhas distribuídas uniformemente para representar o arquivo completo de forma fidedigna sem estourar limites da IA."
                else:
                    raw_text = df_clean.to_csv(index=False)
                
                progress_status.write(f"📊 Amostra uniforme gerada com sucesso ({df_clean.shape[1]} colunas, {df_clean.shape[0]} linhas originais).")
            else:
                # Caso contrário, mantém a amostragem de 100 linhas padrão do MVP
                raw_text = df.head(100).to_csv(index=False)
        else:
            raw_text = parse_document(temp_file_path, file_name, ignore_limits=ignore_limits)
            progress_status.write(f"📄 Documento de texto extraído com sucesso ({len(raw_text)} caracteres).")
        
        # --- PASSO 3: Chamada à LLM (Gemini com fallbacks) ---
        progress_status.write("🧠 Enviando dados para inteligência artificial (Gemini)...")
        dashboard_json = generate_dashboard_data(raw_text, math_gift_json, ignore_component_limits=ignore_component_limits)
        
        # --- PASSO 4: Geração do Arquivo HTML ---
        progress_status.write("🎨 Construindo painel estático institucional...")
        
        # Carrega o template HTML
        template_path = os.path.join(os.path.dirname(__file__), "templates", "dashboard_template.html")
        with open(template_path, "r", encoding="utf-8") as f:
            html_template = f.read()
        
        # Injeta os dados gerados pela LLM na tag de Script (apenas a primeira ocorrência do placeholder)
        final_html = html_template.replace("/*DASHBOARD_JSON_PLACEHOLDER*/", dashboard_json, 1)
        
        # --- PASSO 5: Publicação Automática (Vercel) ---
        progress_status.write("🌐 Publicando dashboard de forma segura na nuvem...")
        
        try:
            deploy_url = deploy_dashboard_to_vercel(final_html)
            progress_status.update(label="🚀 Dashboard Publicado com Sucesso!", state="complete", expanded=True)
            
            # Interface de sucesso com o link gerado
            st.success("### 🎉 Seu Dashboard está no ar!")
            st.write("Qualquer cidadão ou gestor pode acessá-lo no link abaixo:")
            st.code(deploy_url, language="text")
            
            # Link clicável
            st.markdown(f"[🔗 Abrir Dashboard em Nova Aba]({deploy_url})")
            
        except VercelDeployError as ve:
            # Em caso de falha de deploy, permitimos o download do HTML local como fallback
            progress_status.update(label="⚠️ Falha na publicação online.", state="error", expanded=True)
            st.error(f"Erro ao publicar na Vercel: {str(ve)}")
            st.info("Você pode baixar e abrir o arquivo do dashboard localmente no seu computador.")
            
            st.download_button(
                label="💾 Baixar Dashboard HTML",
                data=final_html,
                file_name="dashboard_govadash.html",
                mime="text/html"
            )
        
    except FileValidationError as fve:
        progress_status.update(label="❌ Falha na validação do arquivo.", state="error", expanded=True)
        st.error(f"Validação recusada: {str(fve)}")
        
    except Exception as e:
        progress_status.update(label="❌ Ocorreu um erro inesperado.", state="error", expanded=True)
        st.error(f"Erro interno de processamento: {str(e)}")
        
    finally:
        # Garantia de remoção física do arquivo local temporário
        if os.path.exists(temp_file_path):
            try:
                os.remove(temp_file_path)
            except Exception:
                pass

def main():
    # Cabeçalho da aplicação
    st.title("🏛️ GovaDash MVP")
    st.subheader("Gerador Inteligente de Dashboards para Gestão Pública")
    st.write(
        "Faça o upload de relatórios em texto ou planilhas orçamentárias e "
        "gere instantaneamente um dashboard interativo publicado na nuvem."
    )
    
    st.markdown("""
    ### 📊 Quadro Comparativo das Portas de Ingestão
    Compare as diferenças de processamento e parametrização entre cada aba do portal:
    
    | Configuração / Recurso | 🏛️ Entrada MVP | 🧪 Entrada Avançada | ⚡ Avançada Sem Brinde | 📊 Entrada Livre |
    | :--- | :---: | :---: | :---: | :---: |
    | **Limite de Upload** | Até 1.000 lin / 15 col | Sem limites físicos | Sem limites físicos | Sem limites físicos |
    | **Fidelidade Histórica** | Primeiras 100 linhas | Primeiras 100 linhas | Primeiras 100 linhas | Amostragem Espaçada (até 600k char) |
    | **Agregação Pandas** | Ativada (Agregados) | Ativada (Agregados) | Desativada (`"null"`) | Totalmente Omitida |
    | **Limites de Grid** | Máx: 4 KPIs, 3 Graf, 2 Ins | Máx: 4 KPIs, 3 Graf, 2 Ins | Máx: 4 KPIs, 3 Graf, 2 Ins | Máx: 10 KPIs, 8 Graf, 6 Ins |
    | **Persona e Tema** | Gestão Pública Estrita | Gestão Pública Estrita | Gestão Pública Estrita | BI Livre (Contexto Geral) |
    """)

    st.markdown("---")

    # 1. Validação das Chaves de API no Ambiente
    gemini_key = os.getenv("GEMINI_API_KEY")
    vercel_token = os.getenv("VERCEL_TOKEN")
    
    missing_keys = []
    if not gemini_key:
        missing_keys.append("GEMINI_API_KEY")
    if not vercel_token:
        missing_keys.append("VERCEL_TOKEN")
        
    if missing_keys:
        st.warning(
            f"⚠️ **Configuração Pendente:** As variáveis de ambiente {', '.join(missing_keys)} "
            "não foram encontradas no arquivo `.env`. O dashboard poderá ser gerado localmente, "
            "mas a publicação automática na Vercel e chamadas de IA falharão."
        )

    # 2. Subdivisão em quatro abas
    tab_mvp, tab_advanced, tab_advanced_no_gift, tab_advanced_free = st.tabs([
        "🏛️ Entrada MVP (Limites Rígidos)", 
        "🧪 Entrada Avançada (Sem Limites)",
        "⚡ Entrada Avançada Sem Brinde (Sem Limites)",
        "📊 Entrada Avançada Livre (Sem Limites)"
    ])
    
    with tab_mvp:
        st.markdown(
            """
            <div class="disclaimer-box">
                <strong>🏛️ CONFIGURAÇÃO DE PROCESSAMENTO — MODO MVP:</strong><br>
                <ul>
                    <li><strong>Limite de Upload:</strong> Travas rígidas ativas (máx. 1.000 linhas/15 colunas ou 20 páginas).</li>
                    <li><strong>Ingestão de Dados:</strong> Amostra das primeiras 100 linhas (planilhas) ou texto integral (documentos).</li>
                    <li><strong>Cálculos Estatísticos (Pandas):</strong> ATIVADO. Auxilia a precisão numérica da LLM enviando agregações orçamentárias prontas.</li>
                    <li><strong>Composição do Painel (Teto da IA):</strong> Restrita (máximo de 4 KPIs, 3 gráficos e 2 insights).</li>
                    <li><strong>Foco Temático:</strong> Estritamente direcionado para a gestão pública municipal e transparência fiscal.</li>
                </ul>
                <strong>⚠️ AVISO DE PRIVACIDADE E SEGURANÇA (LGPD):</strong> Esta é uma ferramenta de demonstração pública e aberta. É estritamente proibido o upload de dados pessoais identificáveis (PII) ou sigilosos. Anonimize antes de enviar.
            </div>
            """,
            unsafe_allow_html=True
        )
        
        uploaded_file_mvp = st.file_uploader(
            "Selecione um arquivo para processamento MVP",
            type=["csv", "xlsx", "xls", "pdf", "docx"],
            key="uploaded_file_mvp",
            help="Limites: Planilhas de até 1.000 linhas/15 colunas ou documentos de até 20 páginas."
        )
        
        if uploaded_file_mvp is not None:
            if st.button("Gerar Dashboard MVP & Publicar", key="btn_mvp"):
                run_pipeline(uploaded_file_mvp, ignore_limits=False, send_math_gift=True)
                
    with tab_advanced:
        st.markdown(
            """
            <div class="info-box-adv">
                <strong>🧪 CONFIGURAÇÃO DE PROCESSAMENTO — MODO AVANÇADO:</strong><br>
                <ul>
                    <li><strong>Limite de Upload:</strong> Sem limites físicos (ignora as travas de linhas, colunas ou páginas).</li>
                    <li><strong>Ingestão de Dados:</strong> Amostra das primeiras 100 linhas (planilhas) ou texto integral (documentos).</li>
                    <li><strong>Cálculos Estatísticos (Pandas):</strong> ATIVADO. Auxilia a precisão numérica da LLM enviando agregações prontas.</li>
                    <li><strong>Composição do Painel (Teto da IA):</strong> Restrita (máximo de 4 KPIs, 3 gráficos e 2 insights).</li>
                    <li><strong>Foco Temático:</strong> Estritamente direcionado para a gestão pública municipal e transparência fiscal.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        uploaded_file_adv = st.file_uploader(
            "Selecione um arquivo para processamento avançado",
            type=["csv", "xlsx", "xls", "pdf", "docx"],
            key="uploaded_file_adv",
            help="Sem limites: Envie planilhas e documentos de qualquer tamanho."
        )
        
        if uploaded_file_adv is not None:
            if st.button("Gerar Dashboard Avançado & Publicar", key="btn_adv"):
                run_pipeline(uploaded_file_adv, ignore_limits=True, send_math_gift=True)
                
    with tab_advanced_no_gift:
        st.markdown(
            """
            <div class="info-box-adv-no-gift">
                <strong>⚡ CONFIGURAÇÃO DE PROCESSAMENTO — AVANÇADO SEM BRINDE:</strong><br>
                <ul>
                    <li><strong>Limite de Upload:</strong> Sem limites físicos (ignora as travas de linhas, colunas ou páginas).</li>
                    <li><strong>Ingestão de Dados:</strong> Amostra das primeiras 100 linhas (planilhas) ou texto integral (documentos).</li>
                    <li><strong>Cálculos Estatísticos (Pandas):</strong> DESATIVADO. Envia valor nulo para a LLM, forçando a IA a calcular as estatísticas.</li>
                    <li><strong>Composição do Painel (Teto da IA):</strong> Restrita (máximo de 4 KPIs, 3 gráficos e 2 insights).</li>
                    <li><strong>Foco Temático:</strong> Estritamente direcionado para a gestão pública municipal e transparência fiscal.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        uploaded_file_adv_no_gift = st.file_uploader(
            "Selecione um arquivo para processamento avançado sem brinde",
            type=["csv", "xlsx", "xls", "pdf", "docx"],
            key="uploaded_file_adv_no_gift",
            help="Sem limites: Ingestão de planilhas e documentos sem envio de agregados matemáticos."
        )
        
        if uploaded_file_adv_no_gift is not None:
            if st.button("Gerar Dashboard Avançado Sem Brinde & Publicar", key="btn_adv_no_gift"):
                run_pipeline(uploaded_file_adv_no_gift, ignore_limits=True, send_math_gift=False)
                
    with tab_advanced_free:
        st.markdown(
            """
            <div class="info-box-adv-free">
                <strong>📊 CONFIGURAÇÃO DE PROCESSAMENTO — AVANÇADO LIVRE:</strong><br>
                <ul>
                    <li><strong>Limite de Upload:</strong> Sem limites físicos (ignora as travas de linhas, colunas ou páginas).</li>
                    <li><strong>Ingestão de Dados:</strong> Amostragem Uniforme Espaçada (extrai fatias representativas de todo o arquivo até 600.000 caracteres).</li>
                    <li><strong>Cálculos Estatísticos (Pandas):</strong> TOTALMENTE OMITIDO. A chave é removida do payload, forçando análise direta do CSV.</li>
                    <li><strong>Composição do Painel (Teto da IA):</strong> Expandida e Adaptável (máximo de 10 KPIs, 8 gráficos e 6 insights narrativos).</li>
                    <li><strong>Foco Temático:</strong> Livre/Geral (a IA atua como analista de BI adaptável a qualquer tema de planilha/documento).</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        uploaded_file_adv_free = st.file_uploader(
            "Selecione um arquivo para processamento avançado livre",
            type=["csv", "xlsx", "xls", "pdf", "docx"],
            key="uploaded_file_adv_free",
            help="Sem limites: Ingestão de planilhas e documentos com quantidade e tema livres de componentes."
        )
        
        if uploaded_file_adv_free is not None:
            if st.button("Gerar Dashboard Avançado Livre & Publicar", key="btn_adv_free"):
                run_pipeline(uploaded_file_adv_free, ignore_limits=True, send_math_gift=False, ignore_component_limits=True)

if __name__ == "__main__":
    main()
