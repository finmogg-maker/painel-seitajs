#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Arquivo WSGI para deploy no HostGator
Este arquivo é usado pelo Passenger para iniciar a aplicação Flask
"""
import sys
import os

# Adicionar o diretório do projeto ao path Python
sys.path.insert(0, os.path.dirname(__file__))

# Configurar variáveis de ambiente
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = os.getenv('SECRET_KEY', 'GERAR_UMA_CHAVE_SECRETA_FORTE_AQUI')  # IMPORTANTE: Altere esta chave!

# Configurar timezone (opcional, ajuste conforme necessário)
os.environ['TZ'] = 'America/Sao_Paulo'

# Importar o app Flask
try:
    from app import app
    application = app
except Exception as e:
    # Em caso de erro, registrar para debug
    import traceback
    error_log = os.path.join(os.path.dirname(__file__), 'error.log')
    with open(error_log, 'a') as f:
        f.write(f"Error importing app: {str(e)}\n")
        f.write(traceback.format_exc())
    raise

if __name__ == '__main__':
    application.run()

