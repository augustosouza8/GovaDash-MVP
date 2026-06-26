import os
import json
import google.generativeai as genai
from google.generativeai import types
import google.api_core.exceptions as exceptions
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv()

def generate_dashboard_data(raw_data: str, math_gift: str, ignore_component_limits: bool = False) -> str:
    """
    Interage com a API do Gemini enviando o texto bruto e, se aplicável, o brinde matemático.
    Tenta primeiro o modelo gemini-2.5-flash, acionando sequencialmente os fallbacks
    suportados (gemini-2.0-flash -> gemini-flash-latest) em caso de limite de cota.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("Chave de API GEMINI_API_KEY não foi configurada nas variáveis de ambiente (.env).")
        
    genai.configure(api_key=api_key)
    
    # System Prompt customizável dependendo do modo (Livre vs. Restrito)
    if ignore_component_limits:
        system_instruction = """Você é um especialista em análise de dados e inteligência de negócios (BI).
Seu objetivo é analisar as informações fornecidas e estruturar um dashboard analítico sob um contrato de JSON estrito.

Você receberá a seguinte chave de dados:
1. "dados_brutos_extraidos": O texto cru ou dados sem formatação extraídos de documentos/planilhas.

INSTRUÇÕES DE ANÁLISE:
- Analise o texto sob "dados_brutos_extraidos" para extrair as métricas primárias e distribuições de forma autônoma.
- Identifique os temas principais, as métricas chave e as distribuições mais relevantes presentes nos dados para montar seus KPIs e gráficos.
- O dashboard gerado deve ser 100% fidedigno e aderente ao tema e contexto do arquivo enviado pelo usuário (sejam dados orçamentários, relatórios corporativos, benchmarking técnico ou qualquer outro assunto). Evite forçar conceitos de gestão pública municipal se o documento não for deste nicho.

INSTRUÇÕES DE COMPOSIÇÃO DO DASHBOARD (TETO FLEXÍVEL E AUTO-ADAPTÁVEL):
- Crie a quantidade de componentes (KPIs, gráficos e insights) que julgar necessários e adequados para representar de forma exaustiva e fidedigna os dados fornecidos, respeitando os seguintes limites máximos:
  - KPIs: No máximo 10 blocos (para números significativos e métricas importantes).
  - Gráficos (grafico_barras, grafico_linhas, grafico_pizza): No máximo 8 gráficos no total (para distribuições e séries temporais relevantes).
  - Insights Narrativos (texto_insight): No máximo 6 blocos (análises e críticas textuais do contexto).
- EVITAR TRUNCAMENTO DO JSON DE SAÍDA (CRÍTICO): Embora você deva analisar toda a planilha de forma fidedigna, os gráficos individuais não devem conter centenas de pontos. Limite estritamente o tamanho dos arrays de "labels" e "valores" nos gráficos a no máximo 15 a 20 pontos de dados por gráfico (ex: em séries temporais longas de muitos meses/anos, agrupe e consolide os dados por Ano, ou mostre apenas os períodos recentes/relevantes). Nunca liste centenas de itens para não quebrar a transmissão da API.
- Evite omitir dados ou sumarizar excessivamente a ponto de perder a fidedignidade da documentação enviada.

ATENÇÃO: Retorne estritamente o JSON preenchendo todos os campos necessários baseados nos componentes configurados.
"""
    else:
        system_instruction = """Você é um especialista em análise de dados governamentais e gestão pública de prefeituras.
Seu objetivo é analisar as informações fornecidas e estruturar um dashboard analítico sob um contrato de JSON estrito.

Você receberá duas chaves de dados:
1. "dados_brutos_extraidos": O texto cru ou dados sem formatação extraídos de documentos/planilhas.
2. "calculos_previos_python": Agregações matemáticas exatas realizadas no Python (Pandas).

INSTRUÇÕES DE ANÁLISE:
- Priorize a análise dos dados contidos em "calculos_previos_python". Se esses dados forem válidos e lógicos, consuma as métricas e agregações calculadas diretamente dali para montar seus KPIs e gráficos. Isso evita que você erre contas.
- Se "calculos_previos_python" for nulo, incompleto ou incoerente com o documento, analise o texto sob "dados_brutos_extraidos" para extrair as métricas primárias de forma autônoma.
- Foque em trazer insights sobre eficiência orçamentária, gastos públicos, conformidade, e gestão transparente.

INSTRUÇÕES DE COMPOSIÇÃO DO DASHBOARD (LIMITES DE COMPONENTES):
- KPI: No máximo 4 blocos. Exiba números significativos (valores totais, percentuais de progresso).
- Gráficos (grafico_barras, grafico_linhas, grafico_pizza): No máximo 3 gráficos no total. Prefira comparações claras de categorias ou séries de tempo.
- Insights Narrativos (texto_insight): No máximo 2 blocos de análise crítica. Escreva comentários enxutos sobre políticas públicas com vocabulário governamental sóbrio.
- Limite Geral: Não estoure as quantidades sob hipótese alguma.

ATENÇÃO: Retorne estritamente o JSON preenchendo todos os campos necessários baseados nos componentes configurados.
"""

    # Descrição dinâmica do array de componentes no OpenAPI schema
    if ignore_component_limits:
        components_description = "Lista de componentes a serem renderizados no dashboard. Limite flexível: crie no máximo 10 KPIs, 8 gráficos e 6 insights narrativos."
    else:
        components_description = "Lista de componentes a serem renderizados no dashboard. Limite: máx 4 KPIs, 3 gráficos e 2 insights."

    # Definição do Schema OpenAPI nativo para evitar bugs de conversão do Pydantic v2
    dashboard_schema = {
        "type": "OBJECT",
        "properties": {
            "components": {
                "type": "ARRAY",
                "description": components_description,
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "tipo": {
                            "type": "STRING",
                            "enum": ["kpi", "grafico_barras", "grafico_linhas", "grafico_pizza", "texto_insight"],
                            "description": "Tipo do componente."
                        },
                        "titulo": {
                            "type": "STRING",
                            "description": "Título curto descritivo."
                        },
                        "valor": {
                            "type": "STRING",
                            "description": "Valor do KPI formatado (ex: R$ 4,5M, 92.4%). Requerido para KPI."
                        },
                        "tendencia": {
                            "type": "STRING",
                            "enum": ["positivo", "negativo", "neutro"],
                            "description": "Tendência de saúde do indicador. Requerido para KPI."
                        },
                        "labels": {
                            "type": "ARRAY",
                            "items": {"type": "STRING"},
                            "description": "Legendas de dados. Requerido para gráficos."
                        },
                        "valores": {
                            "type": "ARRAY",
                            "items": {"type": "NUMBER"},
                            "description": "Valores numéricos das legendas. Requerido para gráficos."
                        },
                        "conteudo": {
                            "type": "STRING",
                            "description": "Texto contendo o insight analítico. Requerido para texto_insight."
                        }
                    },
                    "required": ["tipo", "titulo"]
                }
            }
        },
        "required": ["components"]
    }

    # Prepara o payload de entrada omitindo completamente 'calculos_previos_python' se ignore_component_limits for True
    if ignore_component_limits:
        payload = {
            "dados_brutos_extraidos": raw_data
        }
    else:
        payload = {
            "dados_brutos_extraidos": raw_data,
            "calculos_previos_python": math_gift
        }
    
    prompt = f"Por favor, analise a seguinte entrada de dados e retorne a configuração do dashboard:\n\n{json.dumps(payload, ensure_ascii=False)}"
    
    # Configuração de geração forçando resposta JSON com o Schema OpenAPI definido
    generation_config = {
        "response_mime_type": "application/json",
        "response_schema": dashboard_schema,
        "temperature": 0.1
    }

    # Cadeia de modelos em ordem de prioridade (nomes exatos retornados por list_models do SDK)
    models_to_try = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-flash-latest",
        "gemini-pro-latest"
    ]

    last_error = None
    for model_name in models_to_try:
        try:
            print(f"Tentando chamada com o modelo: {model_name}...")
            model = genai.GenerativeModel(
                model_name=model_name,
                system_instruction=system_instruction
            )
            response = model.generate_content(
                prompt,
                generation_config=generation_config
            )
            print(f"-> Sucesso com o modelo {model_name}!")
            return response.text
        except Exception as e:
            last_error = e
            print(f"⚠️ Falha no modelo {model_name}: {str(e)}")
            continue

    # Se todos falharem, levanta o último erro encontrado
    raise last_error if last_error else RuntimeError("Todos os modelos de IA falharam no processamento.")
