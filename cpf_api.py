"""
Módulo para integração com APIs reais de consulta de CPF
Suporta múltiplos provedores de API e métodos diretos
"""
import requests
import os
from typing import Dict, Optional
import json
import re
from urllib.parse import urlencode

# Tentar carregar variáveis de ambiente de arquivo .env
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv não instalado, usar apenas variáveis de ambiente do sistema

# Tentar importar GrabberToolAPI
try:
    import grabbertool
    GRABBERTOOL_AVAILABLE = True
except ImportError:
    GRABBERTOOL_AVAILABLE = False

class CPFAPIClient:
    def __init__(self):
        # Configurações de API (definir em variáveis de ambiente)
        self.serasa_api_key = os.getenv('SERASA_API_KEY', '')
        self.serasa_api_url = os.getenv('SERASA_API_URL', 'https://api.serasa.com.br/v1/consulta-cpf')
        
        self.receita_federal_token = os.getenv('RECEITA_FEDERAL_TOKEN', '')
        self.receita_federal_url = os.getenv('RECEITA_FEDERAL_URL', 'https://www.receita.fazenda.gov.br/Servicos/CPF/ConsultaSituacao/ConsultaPublica.asp')
        
        self.queromeusdados_api_key = os.getenv('QUEROMEUSDADOS_API_KEY', '')
        self.queromeusdados_url = os.getenv('QUEROMEUSDADOS_URL', 'https://api.queromeusdados.com.br/v1/cpf')
        
        # API Key do CPF Hub (fornecida pelo usuário)
        self.cpfhub_api_key = os.getenv('CPFHUB_API_KEY', 'c088f1b3c594d0c569701f06f31739a213c911661696e13e2ebcfe90788ba4ab')
        self.cpfhub_api_url = os.getenv('CPFHUB_API_URL', 'https://api.cpfhub.io/v1/consultar')
        
        # API Key principal para consulta de CPF (mantida para compatibilidade)
        self.cpf_api_key = os.getenv('CPF_API_KEY', '')
        self.cpf_api_url = os.getenv('CPF_API_URL', 'https://api.cpf.com.br/v1/consultar')
        
        # Headers padrão
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def consultar_serasa(self, cpf: str) -> Optional[Dict]:
        """
        Consulta CPF na API Serasa
        Requer: SERASA_API_KEY configurada
        """
        if not self.serasa_api_key:
            return None
        
        try:
            response = requests.post(
                self.serasa_api_url,
                headers={
                    **self.headers,
                    'Authorization': f'Bearer {self.serasa_api_key}'
                },
                json={'cpf': cpf},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Erro ao consultar Serasa: {e}")
        
        return None
    
    def consultar_receita_federal(self, cpf: str) -> Optional[Dict]:
        """
        Consulta situação cadastral na Receita Federal
        Nota: A Receita Federal não fornece API pública oficial
        Este método tenta fazer scraping (pode não funcionar)
        """
        # A Receita Federal não tem API pública oficial
        # Este é um placeholder para integração futura
        return None
    
    def consultar_queromeusdados(self, cpf: str) -> Optional[Dict]:
        """
        Consulta CPF na API Quero Meus Dados
        Requer: QUEROMEUSDADOS_API_KEY configurada
        """
        if not self.queromeusdados_api_key:
            return None
        
        try:
            response = requests.post(
                self.queromeusdados_url,
                headers={
                    **self.headers,
                    'X-API-Key': self.queromeusdados_api_key
                },
                json={'cpf': cpf},
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Erro ao consultar Quero Meus Dados: {e}")
        
        return None
    
    def consultar_grabbertool_direto(self, cpf: str) -> Optional[Dict]:
        """
        Consulta CPF usando método direto (biblioteca local ou scraping)
        Repositório: https://github.com/mdsdias/GrabberToolAPI
        Usa biblioteca local se disponível, sem depender de API externa
        """
        try:
            cpf_limpo = ''.join(filter(str.isdigit, cpf))
            
            # Prioridade: usar biblioteca diretamente (método local, sem API externa)
            if GRABBERTOOL_AVAILABLE:
                try:
                    consulta = grabbertool.search()
                    resultado = consulta.cpf(cpf_limpo)
                    
                    if resultado and isinstance(resultado, dict):
                        # Formatar dados retornados
                        return {
                            'cpf': resultado.get('cpf', resultado.get('NU_CPF', cpf_limpo)),
                            'nome': resultado.get('nome', resultado.get('NO_PESSOA_FISICA', resultado.get('name', ''))),
                            'data_nascimento': resultado.get('data_nascimento', resultado.get('DT_NASCIMENTO', resultado.get('dataNascimento', resultado.get('birth_date', '')))),
                            'situacao_cadastral': resultado.get('situacao', resultado.get('situacao_cadastral', resultado.get('status', ''))),
                            'sexo': resultado.get('sexo', resultado.get('CO_SEXO', resultado.get('gender', ''))),
                            'nome_mae': resultado.get('nome_mae', resultado.get('NO_MAE', resultado.get('mother_name', ''))),
                            'endereco': resultado.get('endereco', resultado.get('address', {})),
                            'telefone': resultado.get('telefone', resultado.get('phone', '')),
                            'email': resultado.get('email', ''),
                            'dados_completos': resultado
                        }
                except Exception as e:
                    print(f"Erro ao usar biblioteca GrabberTool localmente: {e}")
            
            # Fallback: tentar endpoint (mas prioriza método local acima)
            # Este método tenta usar a biblioteca local primeiro, que não depende de API externa
            endpoints = [
                f'https://tool.grabbertool.cloudns.cl/api/cpf/{cpf_limpo}',
                f'http://tool.grabbertool.cloudns.cl/api/cpf/{cpf_limpo}',
                f'https://tool.grabbertool.cloudns.cl/cpf/{cpf_limpo}',
                f'http://tool.grabbertool.cloudns.cl/cpf/{cpf_limpo}',
            ]
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/json, */*',
            }
            
            for endpoint in endpoints:
                try:
                    response = requests.get(endpoint, headers=headers, timeout=15)
                    
                    if response.status_code == 200:
                        try:
                            data = response.json()
                            
                            if data and isinstance(data, dict):
                                return {
                                    'cpf': data.get('cpf', data.get('NU_CPF', cpf_limpo)),
                                    'nome': data.get('nome', data.get('NO_PESSOA_FISICA', data.get('name', ''))),
                                    'data_nascimento': data.get('data_nascimento', data.get('DT_NASCIMENTO', data.get('dataNascimento', data.get('birth_date', '')))),
                                    'situacao_cadastral': data.get('situacao', data.get('situacao_cadastral', data.get('status', ''))),
                                    'sexo': data.get('sexo', data.get('CO_SEXO', data.get('gender', ''))),
                                    'nome_mae': data.get('nome_mae', data.get('NO_MAE', data.get('mother_name', ''))),
                                    'endereco': data.get('endereco', data.get('address', {})),
                                    'telefone': data.get('telefone', data.get('phone', '')),
                                    'email': data.get('email', ''),
                                    'dados_completos': data
                                }
                        except (json.JSONDecodeError, ValueError):
                            continue
                except requests.exceptions.RequestException:
                    continue
                    
        except Exception as e:
            print(f"Erro ao consultar GrabberTool: {e}")
        
        return None
    
    def consultar_grabbertool(self, cpf: str) -> Optional[Dict]:
        """
        Wrapper para método direto (compatibilidade)
        """
        return self.consultar_grabbertool_direto(cpf)
    
    def consultar_sus_direto(self, cpf: str) -> Optional[Dict]:
        """
        Consulta CPF diretamente no sistema SUS sem depender de API externa
        Faz scraping direto do endpoint do SUS
        """
        try:
            cpf_limpo = ''.join(filter(str.isdigit, cpf))
            
            if not cpf_limpo or len(cpf_limpo) != 11:
                return None
            
            # Endpoint direto do SUS (mesmo que as APIs usam internamente)
            url = f"http://dabsistemas.saude.gov.br/sistemas/sadab/js/buscar_cpf_dbpessoa.json.php?cpf={cpf_limpo}"
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'application/json, text/javascript, */*; q=0.01',
                'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept-Encoding': 'gzip, deflate',
                'Connection': 'keep-alive',
                'Referer': 'http://dabsistemas.saude.gov.br/',
                'X-Requested-With': 'XMLHttpRequest'
            }
            
            # Fazer requisição direta (não é uma "API" externa, é o próprio sistema do SUS)
            session = requests.Session()
            session.headers.update(headers)
            
            response = session.get(url, timeout=15, allow_redirects=True)
            
            if response.status_code == 200:
                try:
                    # Tentar JSON primeiro
                    dados = response.json()
                    
                    # Verificar se retornou dados válidos
                    if dados and isinstance(dados, dict) and dados.get('NU_CPF'):
                        # Converter código de sexo para texto
                        codigo_sexo = dados.get('CO_SEXO', '')
                        sexo = ''
                        if codigo_sexo == 'M':
                            sexo = 'Masculino'
                        elif codigo_sexo == 'F':
                            sexo = 'Feminino'
                        else:
                            sexo = codigo_sexo or 'Não informado'
                        
                        return {
                            'cpf': dados.get('NU_CPF', cpf_limpo),
                            'nome': dados.get('NO_PESSOA_FISICA', ''),
                            'data_nascimento': dados.get('DT_NASCIMENTO', ''),
                            'sexo': sexo,
                            'nome_mae': dados.get('NO_MAE', ''),
                            'dados_completos': dados
                        }
                    elif dados and isinstance(dados, dict):
                        # Se retornou JSON mas sem NU_CPF, pode ter erro
                        if dados.get('erro') or dados.get('error'):
                            return None
                except (json.JSONDecodeError, ValueError):
                    # Se não for JSON, tentar parsear como texto
                    texto = response.text.strip()
                    if texto and not texto.startswith('<'):
                        # Pode ser JSON mal formatado ou texto
                        try:
                            # Tentar limpar e converter
                            texto_limpo = re.sub(r'[^\x20-\x7E]', '', texto)
                            if texto_limpo.startswith('{'):
                                dados = json.loads(texto_limpo)
                                if dados.get('NU_CPF'):
                                    codigo_sexo = dados.get('CO_SEXO', '')
                                    sexo = 'Masculino' if codigo_sexo == 'M' else 'Feminino' if codigo_sexo == 'F' else codigo_sexo or 'Não informado'
                                    return {
                                        'cpf': dados.get('NU_CPF', cpf_limpo),
                                        'nome': dados.get('NO_PESSOA_FISICA', ''),
                                        'data_nascimento': dados.get('DT_NASCIMENTO', ''),
                                        'sexo': sexo,
                                        'nome_mae': dados.get('NO_MAE', ''),
                                        'dados_completos': dados
                                    }
                        except:
                            pass
                            
        except requests.exceptions.RequestException as e:
            print(f"Erro ao consultar SUS diretamente: {e}")
        except Exception as e:
            print(f"Erro geral ao consultar SUS: {e}")
        
        return None
    
    def consultar_sus(self, cpf: str) -> Optional[Dict]:
        """
        Consulta CPF usando método direto (wrapper para compatibilidade)
        """
        return self.consultar_sus_direto(cpf)
    
    def consultar_api_brasil(self, cpf: str) -> Optional[Dict]:
        """
        Consulta usando API Brasil (serviço público)
        URL: https://brasilapi.com.br
        Nota: A API Brasil pode não ter endpoint público de CPF
        Este método está preparado para quando a API estiver disponível
        """
        try:
            cpf_limpo = ''.join(filter(str.isdigit, cpf))
            # Tentar diferentes endpoints possíveis
            endpoints = [
                f'https://brasilapi.com.br/api/cpf/v1/{cpf_limpo}',
                f'https://brasilapi.com.br/api/cpf/{cpf_limpo}',
            ]
            
            for url in endpoints:
                try:
                    response = requests.get(url, headers=self.headers, timeout=10)
                    
                    if response.status_code == 200:
                        data = response.json()
                        # Formatar resposta da API Brasil
                        return {
                            'cpf': data.get('cpf', ''),
                            'nome': data.get('nome', ''),
                            'data_nascimento': data.get('dataNascimento', ''),
                            'situacao_cadastral': data.get('situacao', ''),
                            'endereco': {
                                'logradouro': data.get('logradouro', ''),
                                'numero': data.get('numero', ''),
                                'complemento': data.get('complemento', ''),
                                'bairro': data.get('bairro', ''),
                                'cidade': data.get('municipio', ''),
                                'estado': data.get('uf', ''),
                                'cep': data.get('cep', '')
                            }
                        }
                except requests.exceptions.RequestException:
                    continue
        except Exception as e:
            pass  # Silenciar erro, tentar outras APIs
        
        return None
    
    def consultar_cpfhub(self, cpf: str) -> Optional[Dict]:
        """
        Consulta CPF usando a API do CPF Hub (cpfhub.io)
        """
        if not self.cpfhub_api_key:
            return None
        
        try:
            cpf_limpo = ''.join(filter(str.isdigit, cpf))
            
            # Endpoints do CPF Hub - baseado na documentação: https://api.cpfhub.io/cpf/{cpf} com x-api-key
            endpoints = [
                (f'https://api.cpfhub.io/cpf/{cpf_limpo}', 'GET'),  # Formato oficial da documentação
                (f'https://api.cpfhub.io/api/cpf/{cpf_limpo}', 'GET'),
                ('https://api.cpfhub.io/api/cpf', 'POST'),
                ('https://api.cpfhub.io/v1/cpf', 'POST'),
                ('https://api.cpfhub.io/cpf', 'POST'),
                (f'https://api.cpfhub.io/v1/cpf/{cpf_limpo}', 'GET'),
                ('https://api.cpfhub.io/v1/consultar', 'POST'),
                ('https://api.cpfhub.io/consultar', 'POST'),
            ]
            
            # Formatos de autenticação - baseado na documentação: x-api-key (minúsculo)
            auth_headers_list = [
                {'x-api-key': self.cpfhub_api_key},  # Formato da documentação
                {'X-API-KEY': self.cpfhub_api_key},
                {'X-API-Key': self.cpfhub_api_key},
                {'Authorization': f'Bearer {self.cpfhub_api_key}'},
                {'apikey': self.cpfhub_api_key},
            ]
            
            for endpoint_url, method in endpoints:
                for auth_header in auth_headers_list:
                    try:
                        # Montar headers
                        headers = {
                            **self.headers,
                            **auth_header
                        }
                        
                        # Fazer requisição
                        if method == 'GET':
                            response = requests.get(
                                endpoint_url,
                                headers=headers,
                                timeout=15
                            )
                        else:  # POST
                            # Tentar JSON primeiro
                            payload = {'cpf': cpf_limpo}
                            response = requests.post(
                                endpoint_url,
                                headers=headers,
                                json=payload,
                                timeout=15
                            )
                            
                            # Se falhar, tentar form-data
                            if response.status_code not in [200, 201]:
                                headers_form = {k: v for k, v in headers.items() if k != 'Content-Type'}
                                response = requests.post(
                                    endpoint_url,
                                    headers=headers_form,
                                    data=payload,
                                    timeout=15
                                )
                        
                        # Processar resposta
                        if response.status_code in [200, 201]:
                            try:
                                data = response.json()
                                
                                # A resposta pode vir direto ou dentro de 'data'/'resultado'
                                resultado = data
                                if isinstance(data, dict):
                                    resultado = data.get('data', data.get('resultado', data.get('response', data)))
                                
                                if isinstance(resultado, dict):
                                    return {
                                        'cpf': resultado.get('cpf', data.get('cpf', cpf_limpo)),
                                        'nome': resultado.get('nome', resultado.get('name', data.get('nome', data.get('name', '')))),
                                        'data_nascimento': resultado.get('data_nascimento', resultado.get('dataNascimento', resultado.get('nascimento', resultado.get('birth_date', data.get('data_nascimento', data.get('dataNascimento', '')))))),
                                        'situacao_cadastral': resultado.get('situacao', resultado.get('situacao_cadastral', resultado.get('status', resultado.get('situacao_cpf', data.get('situacao', ''))))),
                                        'sexo': resultado.get('sexo', resultado.get('gender', resultado.get('genero', data.get('sexo', '')))),
                                        'endereco': resultado.get('endereco', resultado.get('address', resultado.get('endereco_completo', data.get('endereco', {})))),
                                        'telefone': resultado.get('telefone', resultado.get('phone', resultado.get('telefone_completo', data.get('telefone', '')))),
                                        'email': resultado.get('email', data.get('email', '')),
                                        'dados_completos': data  # Manter dados originais
                                    }
                            except (json.JSONDecodeError, AttributeError):
                                # Se não for JSON, verificar se há dados úteis no texto
                                if response.text:
                                    text = response.text.strip()
                                    if len(text) > 0 and len(text) < 5000:
                                        return {
                                            'cpf': cpf_limpo,
                                            'resposta_raw': text[:1000],
                                            'nota': 'API retornou formato não-JSON'
                                        }
                        
                        # Se retornou erro específico, pular para próximo formato de auth
                        if response.status_code == 401:
                            continue  # Tentar próximo formato de autenticação
                            
                    except requests.exceptions.RequestException:
                        continue  # Tentar próximo endpoint
                    except Exception as e:
                        print(f"Erro ao consultar {endpoint_url}: {e}")
                        continue
                        
        except Exception as e:
            print(f"Erro ao consultar CPF Hub: {e}")
        
        return None
    
    def consultar_cpf_api(self, cpf: str) -> Optional[Dict]:
        """
        Consulta CPF usando a API principal com a chave fornecida
        """
        if not self.cpf_api_key:
            return None
        
        try:
            cpf_limpo = ''.join(filter(str.isdigit, cpf))
            
            # Tentar diferentes formatos de autenticação
            headers_opcoes = [
                {
                    **self.headers,
                    'Authorization': f'Bearer {self.cpf_api_key}',
                    'X-API-Key': self.cpf_api_key
                },
                {
                    **self.headers,
                    'X-API-Key': self.cpf_api_key
                },
                {
                    **self.headers,
                    'Authorization': f'Bearer {self.cpf_api_key}'
                },
                {
                    **self.headers,
                    'apikey': self.cpf_api_key
                }
            ]
            
            # Tentar diferentes endpoints possíveis
            endpoints = [
                self.cpf_api_url,
                f'https://api.cpf.com.br/v1/consultar',
                f'https://api.cpf.com.br/v1/cpf/{cpf_limpo}',
                f'https://api.cpf.com.br/consultar',
                f'https://api.consulta-cpf.com.br/v1/consultar',
                f'https://brasilapi.com.br/api/cpf/v1/{cpf_limpo}'
            ]
            
            for endpoint in endpoints:
                for headers in headers_opcoes:
                    try:
                        # Tentar POST primeiro
                        response = requests.post(
                            endpoint,
                            headers=headers,
                            json={'cpf': cpf_limpo},
                            timeout=10
                        )
                        
                        if response.status_code == 200:
                            data = response.json()
                            return {
                                'cpf': data.get('cpf', cpf_limpo),
                                'nome': data.get('nome', ''),
                                'data_nascimento': data.get('data_nascimento', data.get('dataNascimento', '')),
                                'situacao_cadastral': data.get('situacao', data.get('situacao_cadastral', '')),
                                'sexo': data.get('sexo', ''),
                                'endereco': data.get('endereco', {}),
                                'telefone': data.get('telefone', ''),
                                'email': data.get('email', '')
                            }
                        
                        # Tentar GET se POST falhou
                        if endpoint.endswith(cpf_limpo) or endpoint.endswith('/consultar'):
                            response_get = requests.get(
                                endpoint if endpoint.endswith(cpf_limpo) else f"{endpoint}/{cpf_limpo}",
                                headers=headers,
                                timeout=10
                            )
                            
                            if response_get.status_code == 200:
                                data = response_get.json()
                                return {
                                    'cpf': data.get('cpf', cpf_limpo),
                                    'nome': data.get('nome', ''),
                                    'data_nascimento': data.get('data_nascimento', data.get('dataNascimento', '')),
                                    'situacao_cadastral': data.get('situacao', data.get('situacao_cadastral', '')),
                                    'sexo': data.get('sexo', ''),
                                    'endereco': data.get('endereco', {}),
                                    'telefone': data.get('telefone', ''),
                                    'email': data.get('email', '')
                                }
                    except requests.exceptions.RequestException:
                        continue
                        
        except Exception as e:
            print(f"Erro ao consultar CPF API: {e}")
        
        return None
    
    def consultar_multiplas_apis(self, cpf: str, fonte_preferida: str = None) -> Dict:
        """
        Consulta CPF em múltiplas APIs e consolida resultados
        
        Args:
            cpf: CPF para consultar
            fonte_preferida: 'cpfhub' para CPF Hub, 'sus' para SUS, 'grabbertool' para GrabberTool, None para ordem padrão
        """
        resultados = {
            'cpf': cpf,
            'fontes': [],
            'informacoes': {},
            'erro': None
        }
        
        # Se fonte preferida for SUS, usar APENAS SUS
        if fonte_preferida == 'sus':
            sus_result = self.consultar_sus(cpf)
            if sus_result:
                resultados['informacoes'] = sus_result
                resultados['fontes'].append({
                    'nome': 'CPF 3',
                    'resultado': 'Consulta realizada com sucesso via API pública do SUS',
                    'tipo': 'api',
                    'confiabilidade': 'alta'
                })
                return resultados
            else:
                # Se SUS não funcionou e foi escolhido especificamente, retornar erro
                resultados['erro'] = 'CPF 3 não está disponível no momento. Tente novamente mais tarde ou escolha outra fonte.'
                return resultados
        
        # Se fonte preferida for GrabberTool, usar APENAS GrabberTool
        if fonte_preferida == 'grabbertool':
            grabber_result = self.consultar_grabbertool(cpf)
            if grabber_result:
                resultados['informacoes'] = grabber_result
                resultados['fontes'].append({
                    'nome': 'CPF 2',
                    'resultado': 'Consulta realizada com sucesso via GrabberTool',
                    'tipo': 'api',
                    'confiabilidade': 'alta'
                })
                return resultados
            else:
                # Se GrabberTool não funcionou e foi escolhido especificamente, retornar erro
                resultados['erro'] = 'CPF 2 não está disponível no momento. Tente novamente mais tarde ou escolha outra fonte.'
                return resultados
        
        # Se fonte preferida for CPF Hub, usar APENAS CPF Hub
        if fonte_preferida == 'cpfhub':
            cpfhub_result = self.consultar_cpfhub(cpf)
            if cpfhub_result:
                resultados['informacoes'] = cpfhub_result
                resultados['fontes'].append({
                    'nome': 'CPF 1',
                    'resultado': 'Consulta realizada com sucesso',
                    'tipo': 'api',
                    'confiabilidade': 'alta'
                })
                return resultados
            else:
                # Se CPF Hub não funcionou e foi escolhido especificamente, retornar erro
                resultados['erro'] = 'CPF 1 não está disponível no momento. Tente novamente mais tarde ou escolha outra fonte.'
                return resultados
        
        # Se não foi especificada fonte preferida, usar ordem padrão com fallback
        # Tentar CPF Hub primeiro (API principal fornecida)
        cpfhub_result = self.consultar_cpfhub(cpf)
        if cpfhub_result:
            resultados['informacoes'] = cpfhub_result
            resultados['fontes'].append({
                'nome': 'CPF 1',
                'resultado': 'Consulta realizada com sucesso',
                'tipo': 'api',
                'confiabilidade': 'alta'
            })
            return resultados
        
        # Tentar API principal (se configurada)
        cpf_api_result = self.consultar_cpf_api(cpf)
        if cpf_api_result:
            resultados['informacoes'] = cpf_api_result
            resultados['fontes'].append({
                'nome': 'CPF API',
                'resultado': 'Consulta realizada com sucesso',
                'tipo': 'api',
                'confiabilidade': 'alta'
            })
            return resultados
        
        # Tentar API Brasil (pública e gratuita)
        api_brasil_result = self.consultar_api_brasil(cpf)
        if api_brasil_result:
            resultados['informacoes'] = api_brasil_result
            resultados['fontes'].append({
                'nome': 'API Brasil',
                'resultado': 'Consulta realizada com sucesso',
                'tipo': 'api',
                'confiabilidade': 'alta'
            })
            return resultados
        
        # Tentar Serasa (se configurado)
        serasa_result = self.consultar_serasa(cpf)
        if serasa_result:
            resultados['informacoes'] = self._formatar_serasa(serasa_result)
            resultados['fontes'].append({
                'nome': 'Serasa',
                'resultado': 'Consulta realizada com sucesso',
                'tipo': 'api',
                'confiabilidade': 'alta'
            })
            return resultados
        
        # Tentar Quero Meus Dados (se configurado)
        qmd_result = self.consultar_queromeusdados(cpf)
        if qmd_result:
            resultados['informacoes'] = self._formatar_qmd(qmd_result)
            resultados['fontes'].append({
                'nome': 'Quero Meus Dados',
                'resultado': 'Consulta realizada com sucesso',
                'tipo': 'api',
                'confiabilidade': 'alta'
            })
            return resultados
        
        # Tentar GrabberTool como fallback (apenas se não foi especificado fonte preferida)
        if fonte_preferida not in ['cpfhub', 'sus']:
            grabber_result = self.consultar_grabbertool(cpf)
            if grabber_result:
                resultados['informacoes'] = grabber_result
                resultados['fontes'].append({
                    'nome': 'CPF 2',
                    'resultado': 'Consulta realizada com sucesso via GrabberTool',
                    'tipo': 'api',
                    'confiabilidade': 'alta'
                })
                return resultados
        
        # Tentar API do SUS como fallback (apenas se não foi especificado fonte preferida)
        if fonte_preferida not in ['cpfhub', 'grabbertool']:
            sus_result = self.consultar_sus(cpf)
            if sus_result:
                resultados['informacoes'] = sus_result
                resultados['fontes'].append({
                    'nome': 'CPF 3',
                    'resultado': 'Consulta realizada com sucesso via API pública do SUS',
                    'tipo': 'api',
                    'confiabilidade': 'alta'
                })
                return resultados
        
        # Se nenhuma API funcionou
        resultados['erro'] = 'Nenhuma API configurada ou disponível. Configure as variáveis de ambiente ou verifique sua conexão.'
        return resultados
    
    def _formatar_serasa(self, data: Dict) -> Dict:
        """Formata resposta da Serasa"""
        return {
            'cpf': data.get('cpf', ''),
            'nome': data.get('nome', ''),
            'data_nascimento': data.get('dataNascimento', ''),
            'situacao_cadastral': data.get('situacao', ''),
            'endereco': data.get('endereco', {}),
            'telefone': data.get('telefone', ''),
            'email': data.get('email', '')
        }
    
    def _formatar_qmd(self, data: Dict) -> Dict:
        """Formata resposta do Quero Meus Dados"""
        return {
            'cpf': data.get('cpf', ''),
            'nome': data.get('nome', ''),
            'data_nascimento': data.get('data_nascimento', ''),
            'situacao_cadastral': data.get('situacao', ''),
            'endereco': data.get('endereco', {}),
            'telefone': data.get('telefone', ''),
            'email': data.get('email', '')
        }

