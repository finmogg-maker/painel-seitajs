"""
Módulo para integração com APIs de consulta de CPF por Nome
Suporta múltiplos provedores de API
"""
import requests
import os
from typing import Dict, Optional, List
import json
import re
from urllib.parse import quote, urlencode

# Tentar carregar variáveis de ambiente de arquivo .env
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

class NomeAPIClient:
    def __init__(self):
        # Configurações de API
        self.netrin_api_key = os.getenv('NETRIN_API_KEY', '')
        self.netrin_api_url = os.getenv('NETRIN_API_URL', 'https://api.netrin.com.br/receita-federal/cpf-nome')
        
        # Headers padrão
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        }
    
    def consultar_netrin(self, nome: str) -> Optional[Dict]:
        """
        Consulta CPF por nome usando API Netrin
        Requer: NETRIN_API_KEY configurada
        """
        if not self.netrin_api_key:
            return None
        
        try:
            headers = {
                **self.headers,
                'Authorization': f'Bearer {self.netrin_api_key}'
            }
            
            params = {'nome': nome}
            
            response = requests.get(
                self.netrin_api_url,
                headers=headers,
                params=params,
                timeout=15
            )
            
            if response.status_code == 200:
                data = response.json()
                if data and isinstance(data, dict):
                    return {
                        'cpf': data.get('cpf', ''),
                        'nome': data.get('nome', nome),
                        'data_nascimento': data.get('data_nascimento', ''),
                        'situacao_cadastral': data.get('situacao', ''),
                        'dados_completos': data
                    }
        except Exception as e:
            print(f"Erro ao consultar Netrin: {e}")
        
        return None
    
    def consultar_serpro(self, nome: str) -> Optional[Dict]:
        """
        Consulta CPF por nome usando API Serpro (se disponível)
        """
        try:
            # Serpro pode ter endpoint para consulta por nome
            # Este é um placeholder para quando a API estiver disponível
            serpro_api_key = os.getenv('SERPRO_API_KEY', '')
            if not serpro_api_key:
                return None
            
            headers = {
                **self.headers,
                'Authorization': f'Bearer {serpro_api_key}'
            }
            
            # Endpoint hipotético - ajustar conforme documentação real
            url = 'https://api.serpro.gov.br/consulta-cpf-nome'
            params = {'nome': nome}
            
            response = requests.get(url, headers=headers, params=params, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                if data and isinstance(data, dict):
                    return {
                        'cpf': data.get('cpf', ''),
                        'nome': data.get('nome', nome),
                        'dados_completos': data
                    }
        except Exception as e:
            print(f"Erro ao consultar Serpro: {e}")
        
        return None
    
    def consultar_brasilapi_nome(self, nome: str) -> Optional[Dict]:
        """
        Consulta usando API Brasil (se tiver endpoint de nome)
        """
        try:
            # API Brasil pode não ter endpoint de nome->CPF
            # Tentar diferentes variações
            nome_encoded = quote(nome)
            endpoints = [
                f'https://brasilapi.com.br/api/cpf/v1/nome/{nome_encoded}',
                f'https://brasilapi.com.br/api/cpf/nome/{nome_encoded}',
                f'https://brasilapi.com.br/api/nome-cpf/{nome_encoded}',
            ]
            
            for url in endpoints:
                try:
                    response = requests.get(url, headers=self.headers, timeout=10)
                    if response.status_code == 200:
                        data = response.json()
                        if isinstance(data, dict) and data.get('cpf'):
                            return {
                                'cpf': data.get('cpf', ''),
                                'nome': data.get('nome', nome),
                                'dados_completos': data
                            }
                except:
                    continue
        except Exception as e:
            pass
        
        return None
    
    def gerar_variacoes_nome(self, nome: str) -> List[str]:
        """
        Gera variações do nome (completo, abreviado, etc)
        """
        variações = []
        nome_limpo = nome.strip()
        
        # Nome completo
        variações.append(nome_limpo)
        
        # Dividir nome em partes
        partes = nome_limpo.split()
        
        if len(partes) >= 2:
            # Primeiro nome + último sobrenome
            variações.append(f"{partes[0]} {partes[-1]}")
            
            # Primeiro nome + segundo nome + último sobrenome
            if len(partes) >= 3:
                variações.append(f"{partes[0]} {partes[1]} {partes[-1]}")
            
            # Nome com abreviações de sobrenomes do meio
            if len(partes) >= 4:
                # João Silva Santos -> João S. Santos
                meio_abreviado = ' '.join([p[0] + '.' for p in partes[1:-1]])
                variações.append(f"{partes[0]} {meio_abreviado} {partes[-1]}")
            
            # Todas as primeiras letras + último sobrenome
            if len(partes) >= 3:
                inicials = '. '.join([p[0] + '.' for p in partes[:-1]])
                variações.append(f"{initials} {partes[-1]}")
        
        # Remover duplicatas mantendo ordem
        seen = set()
        variações_únicas = []
        for v in variações:
            v_lower = v.lower().strip()
            if v_lower and v_lower not in seen:
                seen.add(v_lower)
                variações_únicas.append(v)
        
        return variações_únicas
    
    def consultar_multiplas_apis_nome_com_variacoes(self, nome: str) -> Dict:
        """
        Consulta CPF por nome testando todas as variações do nome
        """
        resultados = {
            'nome': nome,
            'cpfs_encontrados': [],
            'variacoes_testadas': [],
            'fontes': [],
            'erro': None
        }
        
        # Gerar variações do nome
        variacoes = self.gerar_variacoes_nome(nome)
        resultados['variacoes_testadas'] = variacoes
        
        # Tentar buscar CPF para cada variação
        cpf_encontrados = {}  # Usar dict para evitar duplicatas
        
        for variacao in variacoes:
            try:
                # Tentar Netrin
                netrin_result = self.consultar_netrin(variacao)
                if netrin_result and netrin_result.get('cpf'):
                    cpf = netrin_result.get('cpf')
                    if cpf not in cpf_encontrados:
                        cpf_encontrados[cpf] = {
                            **netrin_result,
                            'variacao_usada': variacao,
                            'fonte': 'Netrin API'
                        }
                
                # Tentar Serpro
                serpro_result = self.consultar_serpro(variacao)
                if serpro_result and serpro_result.get('cpf'):
                    cpf = serpro_result.get('cpf')
                    if cpf not in cpf_encontrados:
                        cpf_encontrados[cpf] = {
                            **serpro_result,
                            'variacao_usada': variacao,
                            'fonte': 'Serpro API'
                        }
                
                # Tentar API Brasil
                brasilapi_result = self.consultar_brasilapi_nome(variacao)
                if brasilapi_result and brasilapi_result.get('cpf'):
                    cpf = brasilapi_result.get('cpf')
                    if cpf not in cpf_encontrados:
                        cpf_encontrados[cpf] = {
                            **brasilapi_result,
                            'variacao_usada': variacao,
                            'fonte': 'API Brasil'
                        }
                        
            except Exception as e:
                print(f"Erro ao buscar variação '{variacao}': {e}")
                continue
        
        # Adicionar CPFs encontrados aos resultados
        if cpf_encontrados:
            resultados['cpfs_encontrados'] = list(cpf_encontrados.values())
            resultados['fontes'].append({
                'nome': 'API de CPF por Nome',
                'resultado': f'Encontrados {len(cpf_encontrados)} CPF(s) testando {len(variacoes)} variações do nome',
                'tipo': 'api',
                'confiabilidade': 'alta'
            })
        else:
            resultados['erro'] = f'Nenhum CPF encontrado para as {len(variacoes)} variações testadas do nome.'
        
        return resultados
    
    def consultar_multiplas_apis_nome(self, nome: str) -> Dict:
        """
        Consulta CPF por nome em múltiplas APIs
        """
        resultados = {
            'nome': nome,
            'cpfs_encontrados': [],
            'fontes': [],
            'erro': None
        }
        
        # Tentar Netrin primeiro (se configurado)
        netrin_result = self.consultar_netrin(nome)
        if netrin_result and netrin_result.get('cpf'):
            resultados['cpfs_encontrados'].append(netrin_result)
            resultados['fontes'].append({
                'nome': 'Netrin API',
                'resultado': 'Consulta realizada com sucesso',
                'tipo': 'api',
                'confiabilidade': 'alta'
            })
            return resultados
        
        # Tentar Serpro (se configurado)
        serpro_result = self.consultar_serpro(nome)
        if serpro_result and serpro_result.get('cpf'):
            resultados['cpfs_encontrados'].append(serpro_result)
            resultados['fontes'].append({
                'nome': 'Serpro API',
                'resultado': 'Consulta realizada com sucesso',
                'tipo': 'api',
                'confiabilidade': 'alta'
            })
            return resultados
        
        # Tentar API Brasil
        brasilapi_result = self.consultar_brasilapi_nome(nome)
        if brasilapi_result and brasilapi_result.get('cpf'):
            resultados['cpfs_encontrados'].append(brasilapi_result)
            resultados['fontes'].append({
                'nome': 'API Brasil',
                'resultado': 'Consulta realizada com sucesso',
                'tipo': 'api',
                'confiabilidade': 'média'
            })
            return resultados
        
        # Se nenhuma API funcionou
        resultados['erro'] = 'Nenhuma API configurada ou disponível para consulta de CPF por nome.'
        return resultados

