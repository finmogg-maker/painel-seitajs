# 🔐 Variáveis de Ambiente para o Render

## ⚠️ OBRIGATÓRIA (Importante)

### **1. SECRET_KEY** ✅ **ADICIONE ESTA!**

**Nome da Variável:**
```
SECRET_KEY
```

**Valor:**
Gere uma chave aleatória de 64 caracteres. Você pode:

**Opção 1: Gerar online:**
- Acesse: https://www.grc.com/passwords.htm
- Clique em "64 Random Alpha-Numeric Characters"
- Copie a chave gerada

**Opção 2: Gerar via Python:**
```python
import secrets
print(secrets.token_hex(32))
```

**Exemplo de valor:**
```
a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6q7r8s9t0u1v2w3x4y5z6a7b8c9d0e1f2
```

**Para que serve:**
- Criptografia de sessões Flask
- Segurança de cookies e autenticação
- **IMPORTANTE: Não compartilhe esta chave!**

---

## 📊 OPCIONAIS (Melhoram funcionalidades)

### **2. HIBP_API_KEY** (Opcional mas Recomendado)

**Nome da Variável:**
```
HIBP_API_KEY
```

**Valor:**
1. Acesse: https://haveibeenpwned.com/API/Key
2. Crie uma conta gratuita
3. Confirme seu email
4. Copie a chave API gerada

**Para que serve:**
- Melhor performance na verificação de vazamentos
- Mais requisições por minuto
- Sem limite de rate

**Se não adicionar:** Funciona, mas pode ter limite de requisições.

---

### **3. SERASA_API_KEY** (Opcional)

**Nome da Variável:**
```
SERASA_API_KEY
```

**Valor:**
- Obtenha em: https://api.serasa.com.br (serviço pago)
- Ou deixe em branco se não tiver

**Para que serve:**
- Consulta de CPF na Serasa

**Se não adicionar:** Site funciona normalmente, mas não consulta Serasa.

---

### **4. QUEROMEUSDADOS_API_KEY** (Opcional)

**Nome da Variável:**
```
QUEROMEUSDADOS_API_KEY
```

**Valor:**
- Obtenha em: https://api.queromeusdados.com.br (serviço pago)
- Ou deixe em branco se não tiver

**Para que serve:**
- Consulta alternativa de CPF

**Se não adicionar:** Site funciona normalmente.

---

### **5. FLASK_DEBUG** (Opcional)

**Nome da Variável:**
```
FLASK_DEBUG
```

**Valor:**
```
False
```

**Para que serve:**
- Controla modo debug
- **SEMPRE use `False` em produção**

**IMPORTANTE:** Nunca use `True` em produção!

---

## ✅ RESUMO - O que você DEVE adicionar no Render:

### **MÍNIMO (Obrigatório):**

| Nome | Valor | Exemplo |
|------|-------|---------|
| `SECRET_KEY` | Gere uma chave de 64 caracteres | `a1b2c3d4e5f6g7h8...` |

### **RECOMENDADO (Para melhor funcionalidade):**

| Nome | Valor | Onde obter |
|------|-------|------------|
| `HIBP_API_KEY` | Sua chave HIBP | https://haveibeenpwned.com/API/Key |
| `FLASK_DEBUG` | `False` | Sempre False em produção |

### **OPCIONAL (Só se tiver):**

| Nome | Valor |
|------|-------|
| `SERASA_API_KEY` | Sua chave Serasa (se tiver) |
| `QUEROMEUSDADOS_API_KEY` | Sua chave QMD (se tiver) |
| `INTELX_API_KEY` | Sua chave IntelX (se tiver) |
| `LEAKCHECK_API_KEY` | Sua chave LeakCheck (se tiver) |

---

## 🚀 PASSO A PASSO NO RENDER

1. **No Render, vá em "Environment":**
   - No seu Web Service
   - Clique na aba "Environment"

2. **Adicione SECRET_KEY:**
   - **Key:** `SECRET_KEY`
   - **Value:** Cole a chave gerada (64 caracteres)
   - Clique em "Add"

3. **Adicione FLASK_DEBUG:**
   - **Key:** `FLASK_DEBUG`
   - **Value:** `False`
   - Clique em "Add"

4. **Adicione HIBP_API_KEY (opcional):**
   - **Key:** `HIBP_API_KEY`
   - **Value:** Cole sua chave do Have I Been Pwned
   - Clique em "Add"

5. **Salve e faça redeploy:**
   - Clique em "Save Changes"
   - O Render vai fazer redeploy automaticamente

---

## 🎯 EXEMPLO VISUAL

No Render, você deve ver:

```
┌─────────────────────┬─────────────────────────────────────────────┐
│ NAME_OF_VARIABLE    │ VALUE                                       │
├─────────────────────┼─────────────────────────────────────────────┤
│ SECRET_KEY          │ a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6...         │
│ FLASK_DEBUG         │ False                                       │
│ HIBP_API_KEY        │ sua-chave-hibp-aqui                        │
└─────────────────────┴─────────────────────────────────────────────┘
```

---

## ⚠️ IMPORTANTE

- ✅ **SECRET_KEY** = OBRIGATÓRIA (adicione!)
- ✅ **FLASK_DEBUG** = Use `False` sempre
- ⚠️ **Outras** = Opcionais, só se tiver as chaves

---

## 🔒 SEGURANÇA

- **NUNCA** compartilhe suas chaves API
- **NUNCA** faça commit de chaves no Git
- Use apenas no Render (Environment Variables)
- Cada chave deve ser única e secreta

---

## 📝 RESUMO RÁPIDO

**Mínimo que você precisa:**
1. `SECRET_KEY` = Gere uma chave de 64 caracteres
2. `FLASK_DEBUG` = `False`

**Recomendado:**
3. `HIBP_API_KEY` = Obtenha gratuitamente em haveibeenpwned.com/API/Key

Pronto! Isso é suficiente para o site funcionar no Render.

