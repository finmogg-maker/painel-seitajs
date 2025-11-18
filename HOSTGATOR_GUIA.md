# 🚀 Guia de Deploy no HostGator - Passo a Passo

## 📋 Pré-requisitos

- Conta HostGator ativada
- Acesso ao cPanel
- Python 3.x disponível no seu plano (verifique se seu plano suporta)
- Acesso via FTP/SFTP ou File Manager do cPanel

---

## 📝 PASSO 1: Preparar os Arquivos Localmente

### 1.1 Criar arquivo `passenger_wsgi.py`

Crie um arquivo chamado `passenger_wsgi.py` na raiz do projeto:

```python
#!/usr/bin/env python
# -*- coding: utf-8 -*-
import sys
import os

# Adicionar o diretório do projeto ao path
sys.path.insert(0, os.path.dirname(__file__))

# Configurar variáveis de ambiente
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = 'SUA_SECRET_KEY_AQUI'  # Use uma chave segura!

# Importar o app Flask
from app import app as application

if __name__ == '__main__':
    application.run()
```

**⚠️ IMPORTANTE**: Substitua `'SUA_SECRET_KEY_AQUI'` por uma chave secreta forte. Gere uma com:
```python
import secrets
print(secrets.token_hex(32))
```

### 1.2 Criar arquivo `.htaccess`

Crie um arquivo `.htaccess` na raiz do projeto:

```apache
PassengerEnabled On
PassengerAppRoot /home/USUARIO/public_html
PassengerPython /usr/bin/python3
PassengerAppType wsgi
PassengerStartupFile passenger_wsgi.py
```

**⚠️ IMPORTANTE**: Substitua `/home/USUARIO/public_html` pelo caminho real do seu servidor HostGator. Você encontrará isso no cPanel → "Show PHP Version" ou "Select PHP Version".

---

## 📦 PASSO 2: Preparar o Projeto para Upload

### 2.1 Estrutura de arquivos necessários

Certifique-se de ter estes arquivos na raiz:
- ✅ `app.py`
- ✅ `passenger_wsgi.py` (criado no passo 1.1)
- ✅ `.htaccess` (criado no passo 1.2)
- ✅ `requirements.txt`
- ✅ `database.py`
- ✅ `auth_system.py`
- ✅ `middleware.py`
- ✅ `osint_tools.py`
- ✅ `cpf_api.py`
- ✅ `nome_api.py`
- ✅ `vazamentos_api.py`
- ✅ Pasta `templates/`
- ✅ Pasta `static/`

### 2.2 Atualizar `app.py` (se necessário)

Verifique se o final do seu `app.py` está assim:

```python
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
```

---

## 🌐 PASSO 3: Upload dos Arquivos para HostGator

### 3.1 Via File Manager do cPanel (Recomendado)

1. **Acesse o cPanel** da sua conta HostGator
2. **Localize "File Manager"** na seção "Files"
3. **Navegue até `public_html`** (ou `public_html/seu-dominio.com` se usar subdomínio)
4. **Crie uma pasta** para o projeto (ex: `osint` ou deixe na raiz)
5. **Faça upload de todos os arquivos**:
   - Selecione todos os arquivos locais
   - Clique em "Upload"
   - Aguarde o upload completar

### 3.2 Via FTP/SFTP (Alternativa)

1. **Obtenha credenciais FTP** no cPanel → "FTP Accounts"
2. **Use um cliente FTP** (FileZilla, WinSCP, etc.)
3. **Conecte ao servidor**:
   - Host: `ftp.seusite.com` ou IP fornecido
   - Usuário: seu usuário FTP
   - Senha: sua senha FTP
   - Porta: 21 (FTP) ou 22 (SFTP)
4. **Faça upload** para `public_html/`

---

## ⚙️ PASSO 4: Configurar Python no cPanel

### 4.1 Habilitar Python

1. No cPanel, procure por **"Select Python App"** ou **"Setup Python App"**
2. Se não encontrar, procure por **"Software"** → **"Setup Python App"**
3. Clique em **"Create Application"**

### 4.2 Configurar a Aplicação Python

Configure:
- **Python Version**: Selecione Python 3.x (3.9, 3.10 ou 3.11)
- **App directory**: `/home/USUARIO/public_html/osint` (ou onde você colocou os arquivos)
- **App URL**: `/` ou `/osint` (depende de onde você quer acessar)
- **Startup file**: `passenger_wsgi.py`

### 4.3 Obter o caminho do Python

1. Na página da aplicação Python, você verá algo como:
   ```
   Virtualenv: /home/USUARIO/virtualenv/public_html/osint/3.9/bin/python
   ```
2. **Copie este caminho** (você precisará para o `.htaccess`)

---

## 🔧 PASSO 5: Instalar Dependências

### 5.1 Via Terminal SSH (se disponível)

1. Acesse o **cPanel** → **"Terminal"** ou **"SSH Access"**
2. Navegue até a pasta do projeto:
   ```bash
   cd ~/public_html/osint
   ```
3. Ative o ambiente virtual (criado no passo 4):
   ```bash
   source ~/virtualenv/public_html/osint/3.9/bin/activate
   ```
4. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

### 5.2 Via cPanel (Setup Python App)

1. Na página da aplicação Python criada
2. Procure o botão **"Run Pip Install"** ou similar
3. Digite: `requirements.txt`
4. Clique em **"Install"**

---

## 📝 PASSO 6: Atualizar `.htaccess`

### 6.1 Editar `.htaccess`

Edite o arquivo `.htaccess` que você fez upload e atualize com os caminhos corretos:

```apache
PassengerEnabled On
PassengerAppRoot /home/USUARIO/public_html/osint
PassengerPython /home/USUARIO/virtualenv/public_html/osint/3.9/bin/python
PassengerAppType wsgi
PassengerStartupFile passenger_wsgi.py
PassengerBaseURI /
```

**Substitua**:
- `USUARIO` pelo seu usuário HostGator
- `3.9` pela versão do Python que você escolheu
- `/osint` pelo caminho da sua aplicação

### 6.2 Obter caminhos corretos

Para encontrar os caminhos corretos:
1. No cPanel, vá em **"Select Python App"**
2. Anote os caminhos exibidos na sua aplicação
3. Use esses caminhos no `.htaccess`

---

## 🔐 PASSO 7: Configurar Variáveis de Ambiente

### 7.1 No arquivo `passenger_wsgi.py`

Edite o arquivo `passenger_wsgi.py` e adicione:

```python
import os

# Configurar variáveis de ambiente
os.environ['FLASK_ENV'] = 'production'
os.environ['SECRET_KEY'] = 'SUA_CHAVE_SECRETA_FORTE_AQUI'
os.environ['DATABASE_PATH'] = os.path.join(os.path.dirname(__file__), 'osint_database.db')
```

### 7.2 Gerar Secret Key

Execute localmente:
```python
import secrets
print(secrets.token_hex(32))
```

Copie a chave gerada e use no `passenger_wsgi.py`.

---

## 🗄️ PASSO 8: Configurar Banco de Dados

### 8.1 Permissões de escrita

1. Via File Manager, navegue até a pasta do projeto
2. **Clique com botão direito** na pasta
3. Selecione **"Change Permissions"**
4. Defina permissões para `755` ou `775`
5. O arquivo de banco de dados (`osint_database.db`) precisa de permissão `666` para escrita

### 8.2 Criar banco inicial (se necessário)

Se o banco não existir, ele será criado automaticamente na primeira execução.

---

## ✅ PASSO 9: Testar a Aplicação

### 9.1 Reiniciar a aplicação

1. No cPanel → **"Select Python App"**
2. Encontre sua aplicação
3. Clique em **"Restart"** ou **"Stop"** e depois **"Start"**

### 9.2 Acessar o site

1. Acesse seu domínio: `https://seusite.com/` ou `https://seusite.com/osint`
2. Se aparecer erro, verifique os logs (próximo passo)

---

## 🐛 PASSO 10: Verificar Logs e Erros

### 10.1 Logs de erro

1. No cPanel → **"Select Python App"**
2. Clique em **"View Error Log"** ou **"Error Log"**
3. Verifique erros recentes

### 10.2 Logs do Passenger

1. Via SSH:
   ```bash
   tail -f ~/logs/error_log
   ```

2. Ou via File Manager:
   - Navegue até `~/logs/`
   - Abra `error_log`

### 10.3 Problemas comuns

**Erro 500 (Internal Server Error)**:
- Verifique se o Python está configurado corretamente
- Verifique se as dependências estão instaladas
- Verifique permissões dos arquivos (755 para pastas, 644 para arquivos)

**Erro "No module named 'flask'"**:
- Instale as dependências via SSH ou cPanel
- Verifique se está usando o Python correto

**Erro "Permission denied"**:
- Ajuste permissões: pastas `755`, arquivos `644`, banco de dados `666`

---

## 🔒 PASSO 11: Configurar HTTPS (SSL)

### 11.1 Instalar SSL gratuito (Let's Encrypt)

1. No cPanel, procure por **"SSL/TLS"** ou **"Let's Encrypt"**
2. Clique em **"Run AutoSSL"** ou configure manualmente
3. Aguarde a instalação automática

### 11.2 Forçar HTTPS

Adicione ao `.htaccess`:

```apache
# Forçar HTTPS
RewriteEngine On
RewriteCond %{HTTPS} off
RewriteRule ^(.*)$ https://%{HTTP_HOST}%{REQUEST_URI} [L,R=301]
```

---

## 🎯 PASSO 12: Otimizações Finais

### 12.1 Desabilitar modo debug

Certifique-se de que `FLASK_ENV=production` no `passenger_wsgi.py`.

### 12.2 Configurar timezone

Adicione no `passenger_wsgi.py`:
```python
import os
os.environ['TZ'] = 'America/Sao_Paulo'  # Ajuste para seu timezone
```

---

## 📞 Suporte e Troubleshooting

### Problemas comuns no HostGator:

1. **Python não disponível**: Alguns planos não incluem Python. Verifique seu plano ou contate suporte.

2. **Passenger não funciona**: Alguns servidores HostGator usam versões antigas. Pode ser necessário usar WSGI via `.htaccess` alternativo.

3. **Limites de memória**: HostGator tem limites de RAM. Se seu app usar muita memória, considere otimizar.

### Alternativa: Usar WSGI diretamente

Se Passenger não funcionar, crie um `.htaccess` alternativo:

```apache
RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ passenger_wsgi.py/$1 [L]
```

---

## ✅ Checklist Final

- [ ] Arquivo `passenger_wsgi.py` criado e configurado
- [ ] Arquivo `.htaccess` criado com caminhos corretos
- [ ] Todos os arquivos enviados para o servidor
- [ ] Python configurado no cPanel
- [ ] Dependências instaladas
- [ ] Secret Key configurada
- [ ] Permissões de arquivo corretas (755/644)
- [ ] Banco de dados com permissão de escrita (666)
- [ ] Aplicação reiniciada
- [ ] Site acessível via navegador
- [ ] HTTPS configurado (recomendado)
- [ ] Logs verificados (sem erros)

---

## 🚀 Pronto!

Seu site Flask deve estar funcionando no HostGator! 

**Acesso**: `https://seusite.com/` ou `https://seusite.com/osint`

**Login padrão** (primeiro acesso):
- Email: `finmogg@gmail.com`
- Senha: `MOGG1212`

⚠️ **IMPORTANTE**: Altere a senha do admin após o primeiro login!

---

## 📚 Recursos Adicionais

- [Documentação HostGator](https://www.hostgator.com/help/article/creating-python-applications)
- [Passenger Documentation](https://www.phusionpassenger.com/docs/)
- [Flask Deployment](https://flask.palletsprojects.com/en/latest/deploying/)

