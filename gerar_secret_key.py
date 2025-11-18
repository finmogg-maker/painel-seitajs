#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar uma Secret Key segura para o Flask
Execute este script localmente e copie a chave gerada para o passenger_wsgi.py
"""
import secrets
import sys

# Configurar encoding para evitar erros no Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

print("=" * 60)
print("GERADOR DE SECRET KEY PARA FLASK")
print("=" * 60)
print()
print("Copie a chave abaixo e cole no arquivo passenger_wsgi.py")
print("Substitua a linha:")
print("    os.environ['SECRET_KEY'] = 'GERAR_UMA_CHAVE_SECRETA_FORTE_AQUI'")
print()
print("Por:")
print(f"    os.environ['SECRET_KEY'] = '{secrets.token_hex(32)}'")
print()
print("=" * 60)
print("Chave gerada com sucesso!")
print("IMPORTANTE: Guarde esta chave em seguranca!")
print("=" * 60)

