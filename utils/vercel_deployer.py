import os
import hashlib
import requests
from typing import Dict, Any

class VercelDeployError(Exception):
    """Exceção customizada para falhas de comunicação e deploy na API da Vercel."""
    pass

def deploy_dashboard_to_vercel(html_content: str) -> str:
    """
    Realiza o deploy síncrono do arquivo HTML estático do dashboard na API da Vercel.
    Retorna a URL pública gerada para compartilhamento.
    """
    token = os.getenv("VERCEL_TOKEN")
    if not token:
        raise VercelDeployError(
            "O token de acesso da Vercel (VERCEL_TOKEN) não está configurado no arquivo .env. "
            "Por favor, configure o token para habilitar a publicação automática."
        )
        
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }

    # 1. Preparação do Arquivo
    # O arquivo principal do deploy estático deve ser 'index.html' para abrir na raiz da URL da Vercel
    file_path = "index.html"
    content_bytes = html_content.encode("utf-8")
    file_size = len(content_bytes)
    
    # Calcula o hash SHA-1 do conteúdo do arquivo (requisito da API da Vercel)
    sha1 = hashlib.sha1()
    sha1.update(content_bytes)
    file_sha1 = sha1.hexdigest()

    # 2. Upload do Arquivo para o Storage da Vercel (POST /v2/files)
    # Este passo é obrigatório. Se o arquivo já existe no cache global da Vercel pelo SHA,
    # a API responde imediatamente com sucesso. Caso contrário, faz o upload.
    upload_url = "https://api.vercel.com/v2/files"
    upload_headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/octet-stream",
        "x-vercel-digest": file_sha1
    }
    
    try:
        response_upload = requests.post(upload_url, headers=upload_headers, data=content_bytes, timeout=15)
        if response_upload.status_code not in [200, 201]:
            raise VercelDeployError(
                f"Falha ao realizar upload do arquivo de dashboard (HTTP {response_upload.status_code}): {response_upload.text}"
            )
    except requests.exceptions.RequestException as e:
        raise VercelDeployError(f"Erro de rede ao conectar com o serviço de arquivos da Vercel: {str(e)}")

    # 3. Criação do Deployment (POST /v13/deployments)
    # Criamos o deploy vinculando o arquivo associado ao hash SHA-1 carregado
    deploy_url = "https://api.vercel.com/v13/deployments"
    
    # Nome do projeto (Vercel cria automaticamente se não existir)
    project_name = "govadash-dashboard"
    
    deploy_payload = {
        "name": project_name,
        "target": "production",
        "files": [
            {
                "file": file_path,
                "sha": file_sha1,
                "size": file_size
            }
        ],
        "projectSettings": {
            "framework": None
        }
    }
    
    try:
        response_deploy = requests.post(deploy_url, headers=headers, json=deploy_payload, timeout=20)
        
        if response_deploy.status_code not in [200, 201]:
            raise VercelDeployError(
                f"Falha ao criar o deployment do dashboard (HTTP {response_deploy.status_code}): {response_deploy.text}"
            )
            
        deploy_data = response_deploy.json()
        
        # A API retorna um dicionário contendo "url" com o domínio único gerado.
        # Ex: "govadash-dashboard-f83j19as.vercel.app"
        deploy_domain = deploy_data.get("url")
        if not deploy_domain:
            raise VercelDeployError("A API da Vercel não retornou uma URL válida para o deployment.")
            
        # Garante o protocolo https://
        public_url = f"https://{deploy_domain}"
        return public_url
        
    except requests.exceptions.RequestException as e:
        raise VercelDeployError(f"Erro de rede ao criar deployment na Vercel: {str(e)}")
    except ValueError as e:
        raise VercelDeployError(f"Erro ao analisar o JSON retornado pela API da Vercel: {str(e)}")
