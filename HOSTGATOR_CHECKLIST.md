# ✅ Checklist Rápido - Deploy HostGator

## 📋 Antes de Fazer Upload

- [ ] Execute `python gerar_secret_key.py` e anote a chave gerada
- [ ] Edite `passenger_wsgi.py` e substitua `GERAR_UMA_CHAVE_SECRETA_FORTE_AQUI` pela chave gerada
- [ ] Verifique se todos os arquivos estão na pasta local:
  - [ ] `app.py`
  - [ ] `passenger_wsgi.py` ✅
  - [ ] `.htaccess` ✅
  - [ ] `requirements.txt`
  - [ ] `database.py`
  - [ ] `auth_system.py`
  - [ ] `middleware.py`
  - [ ] `osint_tools.py`
  - [ ] `cpf_api.py`
  - [ ] `nome_api.py`
  - [ ] `vazamentos_api.py`
  - [ ] Pasta `templates/` completa
  - [ ] Pasta `static/` completa

## 🌐 Upload para HostGator

- [ ] Acesse cPanel → File Manager
- [ ] Navegue até `public_html/`
- [ ] Faça upload de TODOS os arquivos
- [ ] Verifique se os arquivos foram enviados corretamente

## ⚙️ Configurar Python no cPanel

- [ ] Acesse cPanel → "Select Python App" ou "Setup Python App"
- [ ] Clique em "Create Application"
- [ ] Selecione Python 3.x (3.9, 3.10 ou 3.11)
- [ ] Defina App directory: `/home/USUARIO/public_html/` (ou onde colocou os arquivos)
- [ ] Defina App URL: `/`
- [ ] Defina Startup file: `passenger_wsgi.py`
- [ ] **COPIE o caminho do Python virtualenv** (você precisará!)

## 📝 Atualizar .htaccess

- [ ] Edite o arquivo `.htaccess` no File Manager
- [ ] Substitua `/home/USUARIO/public_html` pelo caminho real do seu servidor
- [ ] Substitua `/usr/bin/python3` pelo caminho do Python que você copiou
- [ ] Salve o arquivo

## 📦 Instalar Dependências

- [ ] Via SSH: Navegue até a pasta e execute `pip install -r requirements.txt`
- [ ] OU via cPanel: Na página da aplicação Python, use "Run Pip Install" → `requirements.txt`
- [ ] Aguarde a instalação completar

## 🔧 Configurar Permissões

- [ ] Pastas: Permissão `755`
- [ ] Arquivos Python: Permissão `644`
- [ ] `passenger_wsgi.py`: Permissão `644`
- [ ] `.htaccess`: Permissão `644`
- [ ] Banco de dados (`osint_database.db`): Permissão `666` (quando criado)

## ✅ Testar

- [ ] No cPanel → Select Python App → Clique em "Restart"
- [ ] Acesse seu site: `https://seusite.com/`
- [ ] Verifique se não há erro 500
- [ ] Teste login: `finmogg@gmail.com` / `MOGG1212`
- [ ] Se houver erro, verifique logs no cPanel

## 🔒 SSL (Opcional mas Recomendado)

- [ ] Acesse cPanel → SSL/TLS
- [ ] Execute "Run AutoSSL" ou configure Let's Encrypt
- [ ] Aguarde instalação
- [ ] Descomente as linhas de HTTPS no `.htaccess`

## 🎯 Depois de Funcionar

- [ ] ✅ Altere a senha do admin (`finmogg@gmail.com`)
- [ ] ✅ Crie chaves de registro para novos usuários
- [ ] ✅ Teste todas as funcionalidades
- [ ] ✅ Configure backup do banco de dados

---

## 🆘 Problemas?

1. **Erro 500**: Verifique logs em cPanel → Error Log
2. **Python não encontrado**: Verifique se seu plano inclui Python
3. **Módulo não encontrado**: Instale dependências via pip
4. **Permissão negada**: Ajuste permissões dos arquivos
5. **Passenger não funciona**: Verifique caminhos no `.htaccess`

Consulte `HOSTGATOR_GUIA.md` para instruções detalhadas!

