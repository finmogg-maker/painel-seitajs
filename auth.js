const bcrypt = require('bcrypt');
const Database = require('./database');

const db = new Database();

async function criar_conta(email, nome, senha, registration_key = null) {
    // Verificar se email já existe
    const usuario = await db.obter_usuario_por_email(email);
    if (usuario) {
        return {sucesso: false, erro: 'Email already registered'};
    }
    
    // Validar registration key se fornecida
    if (registration_key) {
        const validacao = await db.validar_registration_key(registration_key.trim());
        if (!validacao.valida) {
            return {sucesso: false, erro: validacao.erro || 'Invalid registration key'};
        }
    }
    
    // Hash da senha
    const senha_hash = await bcrypt.hash(senha, 10);
    
    // Verificar se é o primeiro usuário (sem admins)
    const conn = db.getConnection();
    return new Promise((resolve, reject) => {
        conn.get('SELECT COUNT(*) as count FROM usuarios WHERE permissao = ?', ['admin'], async (err, row) => {
            conn.close();
            if (err) {
                reject({sucesso: false, erro: err.message});
                return;
            }
            
            // Se não há admins, tornar o primeiro usuário admin
            const permissao = row.count === 0 ? 'admin' : 'user';
            
            // Criar usuário
            try {
                const resultado = await db.criar_usuario(
                    email,
                    nome,
                    senha_hash,
                    null,
                    permissao
                );
                
                // Se a criação foi bem-sucedida e há registration key, marcá-la como usada
                if (resultado.sucesso && registration_key) {
                    await db.usar_registration_key(registration_key.trim(), email);
                }
                
                resolve(resultado);
            } catch (error) {
                resolve({sucesso: false, erro: error.message});
            }
        });
    });
}

async function fazer_login(email, senha, session) {
    const usuario = await db.obter_usuario_por_email(email);
    
    if (!usuario) {
        return {sucesso: false, erro: 'Invalid email or password'};
    }
    
    if (!usuario.ativo) {
        return {sucesso: false, erro: 'Account is inactive'};
    }
    
    // Verificar senha
    const senha_hash = usuario.senha_hash;
    if (!senha_hash || !(await bcrypt.compare(senha, senha_hash))) {
        return {sucesso: false, erro: 'Invalid email or password'};
    }
    
    // Criar sessão permanente para manter login após reiniciar
    session.user = {
        id: String(usuario.id),
        email: usuario.email,
        name: usuario.nome,
        permissao: usuario.permissao
    };
    session.permanent = true; // Tornar sessão permanente (cookies persistem por 30 dias)
    
    // Atualizar último acesso
    const conn = db.getConnection();
    return new Promise((resolve, reject) => {
        conn.run('UPDATE usuarios SET ultimo_acesso = CURRENT_TIMESTAMP WHERE email = ?', [email], (err) => {
            conn.close();
            if (err) {
                console.error("Error updating last access:", err);
            }
            resolve({sucesso: true, usuario: usuario});
        });
    });
}

function fazer_logout(session) {
    delete session.user;
    return {sucesso: true};
}

function is_authenticated(session) {
    return !!session.user;
}

function get_user_info(session) {
    return session.user || null;
}

async function alterar_senha(email, senha_atual, nova_senha) {
    const usuario = await db.obter_usuario_por_email(email);
    
    if (!usuario) {
        return {sucesso: false, erro: 'User not found'};
    }
    
    if (!usuario.ativo) {
        return {sucesso: false, erro: 'Account is inactive'};
    }
    
    // Verificar senha atual
    const senha_hash = usuario.senha_hash;
    if (!senha_hash || !(await bcrypt.compare(senha_atual, senha_hash))) {
        return {sucesso: false, erro: 'Current password is incorrect'};
    }
    
    // Validar nova senha
    if (nova_senha.length < 6) {
        return {sucesso: false, erro: 'New password must be at least 6 characters'};
    }
    
    // Atualizar senha
    try {
        const nova_senha_hash = await bcrypt.hash(nova_senha, 10);
        const conn = db.getConnection();
        return new Promise((resolve, reject) => {
            conn.run('UPDATE usuarios SET senha_hash = ? WHERE email = ?', [nova_senha_hash, email], (err) => {
                conn.close();
                if (err) {
                    reject({sucesso: false, erro: `Error updating password: ${err.message}`});
                } else {
                    resolve({sucesso: true, mensagem: 'Password changed successfully'});
                }
            });
        });
    } catch (error) {
        return {sucesso: false, erro: `Error updating password: ${error.message}`};
    }
}

module.exports = {
    criar_conta,
    fazer_login,
    fazer_logout,
    is_authenticated,
    get_user_info,
    alterar_senha
};

