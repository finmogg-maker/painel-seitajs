# 🚀 Instruções de Conversão - Python para JavaScript

## ✅ Arquivos Criados

1. ✅ **`package.json`** - Dependências Node.js
2. ✅ **`server.js`** - Servidor Express principal
3. ✅ **`database.js`** - Sistema de banco de dados (SQLite)
4. ✅ **`auth.js`** - Sistema de autenticação
5. ✅ **`middleware.js`** - Middlewares de segurança
6. ✅ **`routes/auth.js`** - Rotas de autenticação

## 📝 Próximos Passos

Você precisa criar os seguintes arquivos baseados no código Python existente:

### 1. Criar pasta `routes/`:
```bash
mkdir routes
```

### 2. Criar `routes/search.js`:
Converter todas as rotas `/api/buscar/*` do `app.py` para Express routes.

### 3. Criar `routes/user.js`:
Converter todas as rotas `/api/user/*` do `app.py`.

### 4. Criar `routes/admin.js`:
Converter todas as rotas `/api/admin/*` do `app.py`.

### 5. Criar pasta `apis/`:
```bash
mkdir apis
```

### 6. Criar `apis/osint_tools.js`:
Converter a classe `OSINTTools` de `osint_tools.py`.

### 7. Criar `apis/cpf_api.js`:
Converter a classe `CPFAPIClient` de `cpf_api.py`.

### 8. Criar `apis/nome_api.js`:
Converter a classe `NomeAPIClient` de `nome_api.py`.

### 9. Criar `apis/vazamentos_api.js`:
Converter a classe `VazamentosAPIClient` de `vazamentos_api.py`.

## 🔄 Padrões de Conversão

### Python → JavaScript

```python
# Python
@app.route('/api/endpoint', methods=['POST'])
def handler():
    data = request.get_json()
    return jsonify({'sucesso': True})
```

```javascript
// JavaScript
router.post('/endpoint', async (req, res) => {
    const data = req.body;
    return res.json({sucesso: true});
});
```

### Database Calls

```python
# Python
usuario = db.obter_usuario_por_email(email)
```

```javascript
// JavaScript
const usuario = await db.obter_usuario_por_email(email);
```

### Sessions

```python
# Python
session['user'] = {'email': email}
user = session.get('user')
```

```javascript
// JavaScript
req.session.user = {email: email};
const user = req.session.user;
```

## ⚙️ Instalação e Execução

```bash
# Instalar dependências
npm install

# Executar servidor
npm start

# Modo desenvolvimento
npm run dev
```

## 🔐 Variáveis de Ambiente

Crie `.env`:
```
SECRET_KEY=suachavesecretaaqui
PORT=5000
NODE_ENV=development
CPFHUB_API_KEY=sua_chave
```

## 📚 Recursos

- Todos os arquivos Python originais estão no repositório
- Use como referência para completar a conversão
- Database usa o mesmo arquivo `.db` (SQLite)

## ⚠️ Notas Importantes

1. Todas as funções de database são **async/await**
2. Sessões usam `req.session` em vez de `session`
3. Use `res.json()` em vez de `jsonify()`
4. Middleware de autenticação: `requireAuth` e `requireAdmin`

