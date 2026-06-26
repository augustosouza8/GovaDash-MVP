## **DOCUMENTO DE ESPECIFICAÇÃO TÉCNICA** 

Módulo MVP: Plataforma GovaDash (Mapeamento Funcional "Lovable + NotebookLM" para Gestão Pública) 

**Autor:** Engenharia de Soluções **Destinatário:** Desenvolvedor(a) Senior **Status:** Pronto para Prototipação **Arquitetura:** Stateless / Híbrida **Stack Sugerida:** Python + LLM API + Vercel **Data:** Junho de 2026 

## **1. Visão Geral do Sistema** 

O **GovaDash** é uma solução GovTech projetada para capacitar servidores de prefeituras municipais a transformarem  dados  brutos  e  relatórios  em  dashboards  analíticos  interativos  ("Conceito  Lovable") acompanhados de insights narrativos profundos ("Conceito NotebookLM"). 

A premissa fundamental do produto é a **eliminação total de fricção** . Atualmente, usuários conseguem gerar estruturas HTML isoladas utilizando LLMs comerciais, contudo, enfrentam barreiras técnicas ao gerenciar, baixar  e  abrir  arquivos  localmente,  além  de  falhas  severas  na  precisão  matemática  de  dados desestruturados. O GovaDash resolve esse gargalo abstraindo a engenharia de prompts em um pipeline invisível e automatizando a publicação do dashboard na nuvem em ambiente web indexável e compartilhável por clique único. 

## **2. Escopo do MVP e Restrições Operacionais (Disclaimers)** 

Para garantir viabilidade técnica imediata, controle de custos de infraestrutura e velocidade de entrega, o escopo deste Produto Mínimo Viável (MVP) foi estritamente delimitado, transferindo inteligência para o código nativo e eliminando dependências complexas de bancos de dados persistentes. 

## **2.1 Limites Rígidos de Ingestão** 

O sistema deverá implementar travas de validação no upload de arquivos, aplicando os seguintes tetos: 

|**Tipo de Arquivo**|**Parâmetro Limite**|**Ação em caso de estouro**|
|---|---|---|
|**Planilhas (Excel / CSV)**|Máximo de 1.000 linhas e 15<br>colunas|Rejeitar upload com alerta amigável ao<br>usuário.|
|**Documentos (PDF /**<br>**Word)**|Até 20 páginas (Aprox. 40.000<br>caracteres)|Rejeitar upload com instrução de<br>fracionamento.|



## **2.2 Exclusões de Escopo Tecnológico (V1)** 

- **Sem Módulos de OCR:** O sistema aceitará exclusivamente PDFs e arquivos Word contendo texto digital selecionável. Uploads contendo imagens escaneadas serão mitigados via validação ou resultarão em dashboard vazio, conforme termos de uso na interface. 

GovaDash MVP - Documento de Especificação Técnica 

1 

- **Sem Arquitetura RAG (Retrieval-Augmented Generation):** Dado que o volume de caracteres foi limitado a 40.000 (perfeitamente comportado dentro da janela de contexto nativa das LLMs modernas), não haverá banco de dados vetorial ou fatiamento de embeddings neste MVP. 

- **Arquitetura Stateless (Sem Persistência):** O sistema não possuirá banco de dados relacional, gerenciamento de contas, logins ou histórico de usuários. Cada processamento é único e independente. Uma vez fechada a janela, o link gerado permanece ativo na infraestrutura de deploy estático, mas a aplicação backend "esquece" a transação. 

## **`⚠️`** | **Requisito Mandatório de Interface (Segurança & LGPD)** 

A tela inicial de upload DEVE exibir um aviso legal (Disclaimer) destacado e de aceite obrigatório informando: _"Esta é uma ferramenta  de  demonstração  pública  e  aberta.  É  estritamente  proibido  o  upload  de  documentos  ou  planilhas  que contenham dados sigilosos, informações pessoais identificáveis (PII) ou quaisquer registros protegidos pela LGPD. Certifique-se de anonimizar os dados antes do envio."_ 

GovaDash MVP - Documento de Especificação Técnica 

2 

## **3. Arquitetura do Pipeline de Dados (Abordagem Híbrida)** 

Para contornar a volatilidade matemática das LLMs e o engessamento do código Python tradicional, o MVP adota um padrão de **Degradação Graciosa (Graceful Degradation)** . O backend atuará como facilitador analítico, gerando cálculos de contingência e entregando redundância controlada para a IA. 

## **3.1 Camada 1: File Parser (Roteador de Tipos)** 

Desenvolvido puramente em Python, este submódulo intercepta o arquivo binário do upload e realiza a extração do conteúdo bruto para estruturas tratáveis em memória (DataFrames e Strings puras): 

- **Arquivos Tabulares (XLS/XLSX/CSV):** Utilizar `pandas` para leitura. Caso encontre linhas em branco ou cabeçalhos nulos, realiza higienização básica. 

- **Arquivos Textuais (PDF/DOCX):** Utilizar bibliotecas de leitura direta de strings (como `PyPDF` , `pdfplumber` ou `python-docx` ). 

## **3.2 Camada 2: Geração Híbrida do "Brinde Matemático"** 

Simultaneamente à extração crua, o código Python tentará executar agregações estatísticas padronizadas (Média, Somas, Contagens por agrupamento léxico de colunas de texto e valores numéricos). Esta tabela resultante é o chamado **"Brinde"** . 

O payload enviado à API da LLM conterá, obrigatoriamente, duas chaves: 

```
{
  "dados_brutos_extraidos": "...Texto cru extraído do PDF ou CSV original...",
  "calculos_previos_python": "...Estrutura agregada gerada de forma automatizada pelo
Pandas..."
}
```

**Lógica de Contingência da LLM:** O prompt instruirá a inteligência a auditar o "Brinde Matemático". Se as colunas estiverem corretas e a agregação nativa do Python fizer sentido lógico frente ao objetivo do documento, a LLM consome esses dados diretamente (economizando tempo e processamento). Caso a planilha seja caótica e as agregações do Python falhem ou gerem saídas nulas, a LLM descarta o brinde e assume o papel de analista primária sobre o texto bruto. 

## **4. O Contrato dos Componentes Dinâmicos (Schema Enforcer)** 

Para mitigar o risco de a LLM gerar tags HTML corrompidas ou layouts que quebrem no navegador do servidor público, a interface gráfica é totalmente desacoplada da IA. A LLM atuará estritamente como fornecedora de dados estruturados através de um **contrato JSON rígido (Componentes Dinâmicos / Formato Lego)** . 

A API utilizada (recomenda-se a API do **Google Gemini via Google AI Studio** devido à ampla e robusta camada gratuita de tokens para desenvolvimento e testes) deverá ser configurada com `response_mime_type="application/json"` , forçando o cumprimento do schema abaixo: 

GovaDash MVP - Documento de Especificação Técnica 

3 

## **4.1 Schema JSON Requerido** 

```
[
  {
    "tipo": "kpi",
    "titulo": "Total de Despesas Empenhadas",
    "valor": "R$ 4.250.120,00",
    "tendencia": "negativo"
  },
  {
    "tipo": "grafico_barras",
    "titulo": "Investimento por Secretaria",
    "labels": ["Saúde", "Educação", "Infraestrutura", "Administração"],
    "valores": [1500000, 1850000, 600000, 300120]
  },
  {
    "tipo": "texto_insight",
    "titulo": "Análise Crítica do Orçamento",
    "conteudo": "Identificou-se uma concentração de 43,5% dos recursos alocados na pasta
de Educação neste período. A secretaria de Infraestrutura apresenta um ritmo de empenho
abaixo da média histórica municipal, sugerindo gargalos na execução de obras públicas."
  }
]
```

GovaDash MVP - Documento de Especificação Técnica 

4 

## **4.2 Componentes Suportados no MVP** 

- `kpi` : Exibe blocos numéricos destacados no topo. Aceita os atributos `titulo` , `valor` e `tendencia` (valores válidos: "positivo", "negativo", "neutro"). 

- `grafico_barras` ou `grafico_linhas` : Alimentam visualizações de série ou comparação. Atributos: `titulo` , array de `labels` (strings) e array de `valores` (numéricos). 

- `grafico_pizza` : Destinado a visões de distribuição percentual. Atributos idênticos ao gráfico de barras. 

- `texto_insight` : Blocos de texto limpo contendo as análises narrativas focadas em políticas públicas e gestão governamental municipal. Atributos: `titulo` e `conteudo` . 

## **5. Frontend, Tema Visual e Publicação Automática (Zero Fricção)** 

## **5.1 Estratégia de Renderização Estática Neutra** 

O frontend será construído sob uma diretriz visual estritamente **neutra e institucional** . Não haverá geração dinâmica de CSS por parte da IA. O desenvolvedor sênior deverá codificar uma estrutura única em HTML, estilizada  com  classes  utilitárias  do **Tailwind  CSS** e  utilizando  a  biblioteca  JavaScript **Chart.js** para montagem dos gráficos. 

Quando o backend obtém o array JSON de "Legos" da LLM, ele injeta esse objeto diretamente dentro de uma tag `<script>` mapeada no template HTML do dashboard. O loop JavaScript nativo lê o JSON e monta as divs e os gráficos de forma sequencial na tela. A paleta de cores padrão adotará tons sóbrios de azulescuro, cinza e branco para manter o rigor institucional dos painéis públicos. 

## **5.2 Motor de Publicação Gratuita Automática** 

Para cumprir a exigência de zerar a fricção sem gerar custos com nuvens proprietárias corporativas (como AWS ou Azure) durante o período de validação e POC, o ecossistema utilizará o seguinte mecanismo assíncrono automatizado via API: 

   - O usuário faz o upload do documento no index da aplicação. 

1. 

2. O pipeline backend processa e monta o arquivo final contendo o HTML gerado e os dados injetados. 

3. A aplicação realiza uma chamada de API autenticada utilizando chaves gratuitas de desenvolvedor para a plataforma **Vercel (Vercel REST API)** ou realiza um commit via API em um repositório controlado no **GitHub Pages** . 

4. O arquivo é publicado como uma página estática instantaneamente sob um hash aleatório exclusivo (Ex: `govadash-public.vercel.app/dashboards/f83j19as.html` ). 

5. A interface principal intercepta o sucesso da requisição, cessa o estado de "carregamento" e exibe o link pronto na tela para o usuário copiar e compartilhar via WhatsApp, e-mail ou canais institucionais. 

## **6. Recomendações de Implementação para o Desenvolvedor** 

- **Orquestrador Rápido:** Avaliar o uso de `Streamlit` ou `FastAPI` em Python para o backend inicial, dado o suporte nativo a componentes web e facilidade de deploy em camadas gratuitas. 

GovaDash MVP - Documento de Especificação Técnica 

5 

- **Resiliência de Prompt:** Configurar o System Prompt da LLM para rejeitar terminantemente qualquer introdução textual fora da estrutura de array JSON configurada. O uso de `Pydantic` no Python para forçar a validação estrutural do retorno da API evitará falhas em tempo de execução. 

- **Desempenho:** Adicionar timeouts curtos nas requisições da API da LLM para evitar travamentos de tela em arquivos textuais extensos próximos do limite de 40.000 caracteres. 

GovaDash MVP - Documento de Especificação Técnica 

6 

