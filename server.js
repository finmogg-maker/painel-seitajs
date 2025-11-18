require('dotenv').config();
const express = require('express');
const session = require('express-session');
const path = require('path');
const cookieParser = require('cookie-parser');
const { log_request } = require('./middleware');

const app = express();
const PORT = process.env.PORT || 5000;

// Configurar sessões
app.use(session({
    secret: process.env.SECRET_KEY || require('crypto').randomBytes(32).toString('hex'),
    resave: false,
    saveUninitialized: false,
    cookie: {
        httpOnly: true,
        secure: process.env.NODE_ENV === 'production',
        sameSite: 'lax',
        maxAge: 30 * 24 * 60 * 60 * 1000 // 30 dias
    }
}));

app.use(cookieParser());
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Middleware para capturar IPs em todas as requisições
app.use(async (req, res, next) => {
    await log_request(req);
    if (req.session.user) {
        req.session.permanent = true;
    }
    next();
});

// Servir arquivos estáticos
app.use('/static', express.static(path.join(__dirname, 'static')));

// Health check endpoints
app.get('/health', (req, res) => {
    res.json({status: 'ok', service: 'OSINT Tool'});
});

app.get('/healthz', (req, res) => {
    res.json({status: 'ok', service: 'OSINT Tool'});
});

app.get('/ping', (req, res) => {
    res.json({status: 'ok', service: 'OSINT Tool'});
});

// Rotas principais
app.get('/', (req, res) => {
    const { is_authenticated } = require('./auth');
    if (req.method === 'HEAD') {
        return res.status(200).end();
    }
    if (!is_authenticated(req.session)) {
        return res.redirect('/login');
    }
    res.sendFile(path.join(__dirname, 'templates', 'index.html'));
});

app.get('/login', (req, res) => {
    const { is_authenticated } = require('./auth');
    if (req.method === 'HEAD') {
        return res.status(200).end();
    }
    if (is_authenticated(req.session)) {
        return res.redirect('/');
    }
    res.sendFile(path.join(__dirname, 'templates', 'login.html'));
});

// Importar rotas
const authRoutes = require('./routes/auth');
const searchRoutes = require('./routes/search');
const userRoutes = require('./routes/user');
const adminRoutes = require('./routes/admin');

app.use('/api/auth', authRoutes);
app.use('/api/buscar', searchRoutes);
app.use('/api/user', userRoutes);
app.use('/api/admin', adminRoutes);
app.use('/admin', adminRoutes);

// Iniciar servidor
app.listen(PORT, () => {
    console.log("=".repeat(50));
    console.log("Seita Research starting...");
    console.log(`Access: http://localhost:${PORT}`);
    console.log("=".repeat(50));
    console.log("Default account created:");
    console.log("  Admin: finmogg@gmail.com / MOGG1212");
    console.log("=".repeat(50));
});

module.exports = app;

