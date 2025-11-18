const Database = require('./database');
const { get_user_info } = require('./auth');
const crypto = require('crypto');

const db = new Database();

function get_client_ip(req) {
    // Verifica headers de proxy
    if (req.headers['x-forwarded-for']) {
        return req.headers['x-forwarded-for'].split(',')[0].trim();
    } else if (req.headers['x-real-ip']) {
        return req.headers['x-real-ip'];
    } else {
        return req.ip || req.connection.remoteAddress;
    }
}

async function log_request(req) {
    // Registrar o acesso no banco de dados
    try {
        // Ignorar requisições estáticas, API admin e login
        if (req.path.startsWith('/static/') || 
            req.path.startsWith('/api/admin/') || 
            req.path === '/login' ||
            req.path.startsWith('/api/auth/')) {
            return;
        }
        
        const ip = get_client_ip(req);
        const user_agent = req.headers['user-agent'] || '';
        const path = req.path;
        const method = req.method;
        const user_id = req.session.user ? req.session.user.id : null;
        
        // Gerar ou obter session_id
        if (!req.session.session_id) {
            req.session.session_id = crypto.randomBytes(16).toString('hex');
        }
        const session_id = req.session.session_id || '';
        
        // Registrar no banco
        await db.registrar_ip(
            ip,
            user_agent,
            path,
            method,
            user_id,
            session_id
        );
    } catch (error) {
        console.error("Error logging request:", error);
    }
}

async function is_admin(user_email = null, session = null) {
    // Verifica se o usuário é admin
    if (!user_email && session) {
        const user = get_user_info(session);
        if (!user) {
            return false;
        }
        user_email = user.email;
    }
    
    if (!user_email) {
        return false;
    }
    
    const usuario = await db.obter_usuario_por_email(user_email);
    if (usuario && usuario.permissao === 'admin') {
        return true;
    }
    
    return false;
}

async function has_permission(user_email = null, required_permission, session = null) {
    // Verifica se o usuário tem a permissão necessária
    if (!user_email && session) {
        const user = get_user_info(session);
        if (!user) {
            return false;
        }
        user_email = user.email;
    }
    
    if (!user_email) {
        return false;
    }
    
    const usuario = await db.obter_usuario_por_email(user_email);
    if (!usuario) {
        return false;
    }
    
    const permissao = usuario.permissao || 'user';
    
    // Hierarquia de permissões
    const permissoes = {
        'user': 0,
        'member': 1,
        'moderator': 2,
        'admin': 3
    };
    
    const user_level = permissoes[permissao] || 0;
    const required_level = permissoes[required_permission] || 0;
    
    return user_level >= required_level;
}

// Middleware Express para autenticação
function requireAuth(req, res, next) {
    const { is_authenticated } = require('./auth');
    if (is_authenticated(req.session)) {
        next();
    } else {
        res.redirect('/login');
    }
}

// Middleware Express para admin
async function requireAdmin(req, res, next) {
    const { is_authenticated } = require('./auth');
    if (!is_authenticated(req.session)) {
        return res.status(401).json({erro: 'Authentication required'});
    }
    
    const user = get_user_info(req.session);
    if (await is_admin(user.email, req.session)) {
        next();
    } else {
        return res.status(403).json({erro: 'Admin access required'});
    }
}

module.exports = {
    get_client_ip,
    log_request,
    is_admin,
    has_permission,
    requireAuth,
    requireAdmin
};

