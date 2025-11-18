# 🚀 Conversão Python/Flask → JavaScript/Node.js

Este projeto foi convertido de Python/Flask para JavaScript/Node.js/Express.

## 📁 Estrutura de Arquivos

### Arquivos Principais Criados:

1. **`package.json`** - Dependências Node.js
2. **`server.js`** - Servidor Express principal
3. **`database.js`** - Classe Database (conversão de `database.py`)
4. **`auth.js`** - Sistema de autenticação (conversão de `auth_system.py`)
5. **`middleware.js`** - Middlewares (conversão de `middleware.py`)

### Rotas (criar na pasta `routes/`):

- **`routes/auth.js`** - Rotas de autenticação
- **`routes/search.js`** - Rotas de busca OSINT
- **`routes/user.js`** - Rotas de perfil do usuário
- **`routes/admin.js`** - Rotas administrativas

### APIs (criar na pasta `apis/`):

- **`apis/osint_tools.js`** - Ferramentas OSINT (conversão de `osint_tools.py`)
- **`apis/cpf_api.js`** - API de CPF (conversão de `cpf_api.py`)
- **`apis/nome_api.js`** - API de Nome (conversão de `nome_api.py`)
- **`apis/vazamentos_api.js`** - API de Vazamentos (conversão de `vazamentos_api.py`)

## ⚙️ Instalação

```bash
# Instalar dependências
npm install

# Executar servidor
npm start

# Modo desenvolvimento (com nodemon)
npm run dev
```

## 🔧 Variáveis de Ambiente

Crie um arquivo `.env` na raiz:

```
SECRET_KEY=suachavesecretaaqui
PORT=5000
NODE_ENV=development
CPFHUB_API_KEY=sua_chave_api
# Adicione outras variáveis conforme necessário
```

## 📝 Notas de Conversão

### Diferenças Principais:

1. **Sessões**: Usa `express-session` em vez de `Flask.session`
2. **Banco de Dados**: `sqlite3` Node.js (mesmo banco SQLite)
3. **Hash de Senhas**: `bcrypt` (mesma biblioteca, versão Node.js)
4. **Rotas**: Estrutura Express em vez de decoradores Flask
5. **Async/Await**: Todas as operações de DB são assíncronas

### Próximos Passos:

1. **Criar arquivos de rotas** na pasta `routes/`
2. **Criar arquivos de APIs** na pasta `apis/`
3. **Testar todas as funcionalidades**
4. **Migrar banco de dados** (se necessário, pode usar o mesmo arquivo `.db`)

## 🎯 Status da Conversão

- ✅ `database.js` - Completo
- ✅ `auth.js` - Completo
- ✅ `middleware.js` - Completo
- ✅ `server.js` - Completo
- ⏳ `routes/auth.js` - Pendente
- ⏳ `routes/search.js` - Pendente
- ⏳ `routes/user.js` - Pendente
- ⏳ `routes/admin.js` - Pendente
- ⏳ `apis/osint_tools.js` - Pendente
- ⏳ `apis/cpf_api.js` - Pendente
- ⏳ `apis/nome_api.js` - Pendente
- ⏳ `apis/vazamentos_api.js` - Pendente

## 📞 Ajuda

Se encontrar problemas na conversão, verifique:

1. Todas as dependências estão instaladas (`npm install`)
2. Variáveis de ambiente estão configuradas
3. Banco de dados existe e tem permissões corretas
4. Porta não está em uso

