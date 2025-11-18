const sqlite3 = require('sqlite3').verbose();
const bcrypt = require('bcrypt');
const path = require('path');
const fs = require('fs');

class Database {
    constructor(dbName = "osint_database.db") {
        this.dbName = dbName;
        this.initDatabase();
    }

    getConnection() {
        return new sqlite3.Database(this.dbName);
    }

    async initDatabase() {
        const db = this.getConnection();
        
        return new Promise((resolve, reject) => {
            db.serialize(() => {
                // Tabela para buscas por nome
                db.run(`
                    CREATE TABLE IF NOT EXISTS nome_buscas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        nome TEXT NOT NULL,
                        resultado TEXT,
                        fonte TEXT,
                        data_busca TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        tipo_busca TEXT
                    )
                `);

                // Tabela para buscas de processos
                db.run(`
                    CREATE TABLE IF NOT EXISTS processo_buscas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        numero_processo TEXT NOT NULL,
                        resultado TEXT,
                        fonte TEXT,
                        data_busca TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        status TEXT
                    )
                `);

                // Tabela para buscas de fotos/imagens
                db.run(`
                    CREATE TABLE IF NOT EXISTS foto_buscas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        termo_busca TEXT NOT NULL,
                        url_imagem TEXT,
                        resultado TEXT,
                        fonte TEXT,
                        data_busca TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        hash_imagem TEXT
                    )
                `);

                // Tabela para buscas de CPF
                db.run(`
                    CREATE TABLE IF NOT EXISTS cpf_buscas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        cpf TEXT NOT NULL,
                        cpf_formatado TEXT,
                        resultado TEXT,
                        fonte TEXT,
                        informacoes TEXT,
                        data_busca TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        status TEXT
                    )
                `);

                // Tabela para histórico de buscas
                db.run(`
                    CREATE TABLE IF NOT EXISTS historico_buscas (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        tipo_busca TEXT NOT NULL,
                        termo_busca TEXT NOT NULL,
                        resultado TEXT,
                        data_busca TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                `);

                // Tabela para registro de IPs
                db.run(`
                    CREATE TABLE IF NOT EXISTS ip_logs (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        ip_address TEXT NOT NULL,
                        user_agent TEXT,
                        path TEXT,
                        method TEXT,
                        user_id TEXT,
                        session_id TEXT,
                        data_acesso TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        country TEXT,
                        city TEXT
                    )
                `);

                // Tabela para usuários e permissões
                db.run(`
                    CREATE TABLE IF NOT EXISTS usuarios (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        email TEXT UNIQUE NOT NULL,
                        nome TEXT,
                        senha_hash TEXT,
                        google_id TEXT UNIQUE,
                        permissao TEXT DEFAULT 'user',
                        ip_whitelist TEXT,
                        ativo INTEGER DEFAULT 1,
                        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        ultimo_acesso TIMESTAMP,
                        profile_picture TEXT
                    )
                `);

                // Verificar e adicionar coluna profile_picture se não existir
                db.all("PRAGMA table_info(usuarios)", (err, columns) => {
                    if (!err) {
                        const columnNames = columns.map(col => col.name);
                        if (!columnNames.includes('profile_picture')) {
                            db.run('ALTER TABLE usuarios ADD COLUMN profile_picture TEXT');
                        }
                    }
                });

                // Tabela para permissões
                db.run(`
                    CREATE TABLE IF NOT EXISTS permissoes (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        usuario_id INTEGER,
                        email TEXT,
                        permissao TEXT NOT NULL,
                        data_atribuicao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        atribuido_por TEXT,
                        FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                    )
                `);

                // Tabela para registration keys
                db.run(`
                    CREATE TABLE IF NOT EXISTS registration_keys (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        key_value TEXT UNIQUE NOT NULL,
                        criado_por TEXT,
                        usado_por TEXT,
                        usado_em TIMESTAMP,
                        ativo INTEGER DEFAULT 1,
                        data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        expira_em TIMESTAMP,
                        uso_maximo INTEGER DEFAULT 1,
                        usos_atuais INTEGER DEFAULT 0
                    )
                `);

                // Criar usuários padrão se não existirem
                db.get("SELECT COUNT(*) as count FROM usuarios WHERE email = ?", ['finmogg@gmail.com'], async (err, row) => {
                    if (err) {
                        console.error("Error checking admin user:", err);
                        resolve();
                        return;
                    }
                    
                    if (row.count === 0) {
                        const senha_hash = await bcrypt.hash('MOGG1212', 10);
                        db.run(`
                            INSERT INTO usuarios (email, nome, senha_hash, permissao)
                            VALUES (?, ?, ?, ?)
                        `, ['finmogg@gmail.com', 'Administrator', senha_hash, 'admin']);
                    } else {
                        const senha_hash = await bcrypt.hash('MOGG1212', 10);
                        db.run('UPDATE usuarios SET senha_hash = ?, permissao = ? WHERE email = ?', 
                            [senha_hash, 'admin', 'finmogg@gmail.com']);
                    }

                    // Conta admin padrão (backup)
                    db.get("SELECT COUNT(*) as count FROM usuarios WHERE email = ?", ['admin@seita.com'], async (err, row) => {
                        if (err) {
                            console.error("Error checking backup admin:", err);
                            db.close();
                            resolve();
                            return;
                        }
                        
                        if (row.count === 0) {
                            const senha_hash = await bcrypt.hash('admin123', 10);
                            db.run(`
                                INSERT INTO usuarios (email, nome, senha_hash, permissao)
                                VALUES (?, ?, ?, ?)
                            `, ['admin@seita.com', 'Administrator', senha_hash, 'admin']);
                        }
                        
                        db.close();
                        resolve();
                    });
                });
            });
        });
    }

    async salvar_busca_nome(nome, resultado, fonte, tipo_busca = "nome") {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                INSERT INTO nome_buscas (nome, resultado, fonte, tipo_busca)
                VALUES (?, ?, ?, ?)
            `, [nome, resultado, fonte, tipo_busca], (err) => {
                db.close();
                if (err) reject(err);
                else resolve();
            });
        });
    }

    async salvar_busca_processo(numero_processo, resultado, fonte, status = "pendente") {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                INSERT INTO processo_buscas (numero_processo, resultado, fonte, status)
                VALUES (?, ?, ?, ?)
            `, [numero_processo, resultado, fonte, status], (err) => {
                db.close();
                if (err) reject(err);
                else resolve();
            });
        });
    }

    async salvar_busca_foto(termo_busca, url_imagem, resultado, fonte, hash_imagem = "") {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                INSERT INTO foto_buscas (termo_busca, url_imagem, resultado, fonte, hash_imagem)
                VALUES (?, ?, ?, ?, ?)
            `, [termo_busca, url_imagem, resultado, fonte, hash_imagem], (err) => {
                db.close();
                if (err) reject(err);
                else resolve();
            });
        });
    }

    async salvar_busca_cpf(cpf, cpf_formatado, resultado, fonte, informacoes, status = "encontrado") {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                INSERT INTO cpf_buscas (cpf, cpf_formatado, resultado, fonte, informacoes, status)
                VALUES (?, ?, ?, ?, ?, ?)
            `, [cpf, cpf_formatado, resultado, fonte, informacoes, status], (err) => {
                db.close();
                if (err) reject(err);
                else resolve();
            });
        });
    }

    async salvar_historico(tipo_busca, termo_busca, resultado) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                INSERT INTO historico_buscas (tipo_busca, termo_busca, resultado)
                VALUES (?, ?, ?)
            `, [tipo_busca, termo_busca, resultado], (err) => {
                db.close();
                if (err) reject(err);
                else resolve();
            });
        });
    }

    async buscar_historico_nome(nome) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.all(`
                SELECT * FROM nome_buscas WHERE nome LIKE ? ORDER BY data_busca DESC
            `, [`%${nome}%`], (err, rows) => {
                db.close();
                if (err) reject(err);
                else resolve(rows.map(r => ({
                    id: r.id,
                    nome: r.nome,
                    resultado: r.resultado,
                    fonte: r.fonte,
                    data_busca: r.data_busca,
                    tipo_busca: r.tipo_busca
                })));
            });
        });
    }

    async buscar_historico_processo(numero_processo) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.all(`
                SELECT * FROM processo_buscas WHERE numero_processo LIKE ? ORDER BY data_busca DESC
            `, [`%${numero_processo}%`], (err, rows) => {
                db.close();
                if (err) reject(err);
                else resolve(rows.map(r => ({
                    id: r.id,
                    numero_processo: r.numero_processo,
                    resultado: r.resultado,
                    fonte: r.fonte,
                    data_busca: r.data_busca,
                    status: r.status
                })));
            });
        });
    }

    async buscar_historico_foto(termo_busca) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.all(`
                SELECT * FROM foto_buscas WHERE termo_busca LIKE ? ORDER BY data_busca DESC
            `, [`%${termo_busca}%`], (err, rows) => {
                db.close();
                if (err) reject(err);
                else resolve(rows.map(r => ({
                    id: r.id,
                    termo_busca: r.termo_busca,
                    url_imagem: r.url_imagem,
                    resultado: r.resultado,
                    fonte: r.fonte,
                    data_busca: r.data_busca,
                    hash_imagem: r.hash_imagem
                })));
            });
        });
    }

    async obter_todas_buscas(limite = 50) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.all(`
                SELECT tipo_busca, termo_busca, resultado, data_busca 
                FROM historico_buscas 
                ORDER BY data_busca DESC 
                LIMIT ?
            `, [limite], (err, rows) => {
                db.close();
                if (err) reject(err);
                else resolve(rows.map(r => ({
                    tipo_busca: r.tipo_busca,
                    termo_busca: r.termo_busca,
                    resultado: r.resultado,
                    data_busca: r.data_busca
                })));
            });
        });
    }

    async registrar_ip(ip_address, user_agent = '', path = '', method = '', user_id = null, session_id = null, country = null, city = null) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                INSERT INTO ip_logs (ip_address, user_agent, path, method, user_id, session_id, country, city)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            `, [ip_address, user_agent, path, method, user_id, session_id, country, city], (err) => {
                db.close();
                if (err) {
                    console.error("Error logging IP:", err);
                    reject(err);
                } else {
                    resolve();
                }
            });
        });
    }

    async obter_ips_recentes(limite = 100) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.all(`
                SELECT * FROM ip_logs 
                ORDER BY data_acesso DESC 
                LIMIT ?
            `, [limite], (err, rows) => {
                db.close();
                if (err) reject(err);
                else resolve(rows.map(r => ({
                    id: r.id,
                    ip_address: r.ip_address,
                    user_agent: r.user_agent,
                    path: r.path,
                    method: r.method,
                    user_id: r.user_id,
                    session_id: r.session_id,
                    data_acesso: r.data_acesso,
                    country: r.country,
                    city: r.city
                })));
            });
        });
    }

    async obter_estatisticas_ips() {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.get('SELECT COUNT(DISTINCT ip_address) as ips_unicos FROM ip_logs', (err, row1) => {
                if (err) {
                    db.close();
                    reject(err);
                    return;
                }
                db.get('SELECT COUNT(*) as total_acessos FROM ip_logs', (err, row2) => {
                    if (err) {
                        db.close();
                        reject(err);
                        return;
                    }
                    db.get('SELECT COUNT(*) as acessos_24h FROM ip_logs WHERE data_acesso > datetime("now", "-24 hours")', (err, row3) => {
                        db.close();
                        if (err) reject(err);
                        else resolve({
                            ips_unicos: row1.ips_unicos,
                            total_acessos: row2.total_acessos,
                            acessos_24h: row3.acessos_24h
                        });
                    });
                });
            });
        });
    }

    async criar_usuario(email, nome = '', senha_hash = null, google_id = null, permissao = 'user') {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                INSERT INTO usuarios (email, nome, senha_hash, google_id, permissao)
                VALUES (?, ?, ?, ?, ?)
            `, [email, nome, senha_hash, google_id, permissao], function(err) {
                db.close();
                if (err) reject({sucesso: false, erro: err.message});
                else resolve({sucesso: true, id: this.lastID});
            });
        });
    }

    async obter_usuario_por_email(email) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.get(`
                SELECT id, email, nome, google_id, permissao, ip_whitelist, ativo, data_criacao, ultimo_acesso, senha_hash, profile_picture
                FROM usuarios WHERE email = ?
            `, [email], (err, row) => {
                db.close();
                if (err) {
                    console.error("Error getting user:", err);
                    resolve(null);
                    return;
                }
                if (row) {
                    resolve({
                        id: row.id,
                        email: row.email,
                        nome: row.nome,
                        google_id: row.google_id,
                        permissao: row.permissao,
                        ip_whitelist: row.ip_whitelist,
                        ativo: row.ativo,
                        data_criacao: row.data_criacao,
                        ultimo_acesso: row.ultimo_acesso,
                        senha_hash: row.senha_hash,
                        profile_picture: row.profile_picture
                    });
                } else {
                    resolve(null);
                }
            });
        });
    }

    async atualizar_permissao(email, permissao, atribuido_por) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.serialize(() => {
                db.run('UPDATE usuarios SET permissao = ? WHERE email = ?', [permissao, email], (err) => {
                    if (err) {
                        db.close();
                        reject({sucesso: false, erro: err.message});
                        return;
                    }
                    db.run(`
                        INSERT INTO permissoes (email, permissao, atribuido_por)
                        VALUES (?, ?, ?)
                    `, [email, permissao, atribuido_por], (err) => {
                        db.close();
                        if (err) reject({sucesso: false, erro: err.message});
                        else resolve({sucesso: true});
                    });
                });
            });
        });
    }

    async listar_usuarios() {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.all(`
                SELECT id, email, nome, google_id, permissao, ip_whitelist, ativo, data_criacao, ultimo_acesso, senha_hash, profile_picture
                FROM usuarios ORDER BY data_criacao DESC
            `, (err, rows) => {
                db.close();
                if (err) resolve([]);
                else resolve(rows.map(r => ({
                    id: r.id,
                    email: r.email,
                    nome: r.nome,
                    google_id: r.google_id,
                    permissao: r.permissao,
                    ip_whitelist: r.ip_whitelist,
                    ativo: r.ativo,
                    data_criacao: r.data_criacao,
                    ultimo_acesso: r.ultimo_acesso,
                    senha_hash: r.senha_hash,
                    profile_picture: r.profile_picture
                })));
            });
        });
    }

    async criar_registration_key(criado_por, expira_em = null, uso_maximo = 1) {
        const crypto = require('crypto');
        const key_value = crypto.randomBytes(32).toString('base64url');
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                INSERT INTO registration_keys (key_value, criado_por, expira_em, uso_maximo)
                VALUES (?, ?, ?, ?)
            `, [key_value, criado_por, expira_em, uso_maximo], function(err) {
                db.close();
                if (err) reject({sucesso: false, erro: err.message});
                else resolve({sucesso: true, key: key_value, id: this.lastID});
            });
        });
    }

    async validar_registration_key(key_value) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.get(`
                SELECT id, key_value, ativo, expira_em, uso_maximo, usos_atuais
                FROM registration_keys WHERE key_value = ?
            `, [key_value], (err, row) => {
                db.close();
                if (err) {
                    resolve({valida: false, erro: err.message});
                    return;
                }
                if (!row) {
                    resolve({valida: false, erro: 'Registration key not found'});
                    return;
                }
                if (!row.ativo) {
                    resolve({valida: false, erro: 'Registration key is inactive'});
                    return;
                }
                if (row.expira_em) {
                    const exp_date = new Date(row.expira_em);
                    if (new Date() > exp_date) {
                        resolve({valida: false, erro: 'Registration key has expired'});
                        return;
                    }
                }
                if (row.usos_atuais >= row.uso_maximo) {
                    resolve({valida: false, erro: 'Registration key usage limit reached'});
                    return;
                }
                resolve({valida: true, key_id: row.id});
            });
        });
    }

    async usar_registration_key(key_value, usado_por) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run(`
                UPDATE registration_keys 
                SET usado_por = ?, usado_em = CURRENT_TIMESTAMP, usos_atuais = usos_atuais + 1
                WHERE key_value = ?
            `, [usado_por, key_value], (err) => {
                if (err) {
                    db.close();
                    reject({sucesso: false, erro: err.message});
                    return;
                }
                db.get('SELECT uso_maximo, usos_atuais FROM registration_keys WHERE key_value = ?', [key_value], (err, row) => {
                    if (!err && row && row.usos_atuais >= row.uso_maximo) {
                        db.run('UPDATE registration_keys SET ativo = 0 WHERE key_value = ?', [key_value]);
                    }
                    db.close();
                    if (err) reject({sucesso: false, erro: err.message});
                    else resolve({sucesso: true});
                });
            });
        });
    }

    async listar_registration_keys() {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.all(`
                SELECT id, key_value, criado_por, usado_por, usado_em, ativo, data_criacao, expira_em, uso_maximo, usos_atuais
                FROM registration_keys ORDER BY data_criacao DESC
            `, (err, rows) => {
                db.close();
                if (err) resolve([]);
                else resolve(rows.map(r => ({
                    id: r.id,
                    key_value: r.key_value,
                    criado_por: r.criado_por,
                    usado_por: r.usado_por,
                    usado_em: r.usado_em,
                    ativo: Boolean(r.ativo),
                    data_criacao: r.data_criacao,
                    expira_em: r.expira_em,
                    uso_maximo: r.uso_maximo,
                    usos_atuais: r.usos_atuais
                })));
            });
        });
    }

    async revogar_registration_key(key_value) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run('UPDATE registration_keys SET ativo = 0 WHERE key_value = ?', [key_value], (err) => {
                db.close();
                if (err) reject({sucesso: false, erro: err.message});
                else resolve({sucesso: true});
            });
        });
    }

    async atualizar_nome_usuario(email, nome) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run('UPDATE usuarios SET nome = ? WHERE email = ?', [nome, email], (err) => {
                db.close();
                if (err) reject({sucesso: false, erro: err.message});
                else resolve({sucesso: true});
            });
        });
    }

    async atualizar_foto_perfil(email, foto_url) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run('UPDATE usuarios SET profile_picture = ? WHERE email = ?', [foto_url, email], (err) => {
                db.close();
                if (err) reject({sucesso: false, erro: err.message});
                else resolve({sucesso: true});
            });
        });
    }

    async remover_foto_perfil(email) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run('UPDATE usuarios SET profile_picture = NULL WHERE email = ?', [email], (err) => {
                db.close();
                if (err) reject({sucesso: false, erro: err.message});
                else resolve({sucesso: true});
            });
        });
    }

    async obter_keys_por_usuario(email) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.all(`
                SELECT id, key_value, criado_por, usado_por, usado_em, ativo, data_criacao, expira_em, uso_maximo, usos_atuais
                FROM registration_keys 
                WHERE usado_por = ? 
                ORDER BY usado_em DESC
            `, [email], (err, rows) => {
                db.close();
                if (err) resolve([]);
                else resolve(rows.map(r => ({
                    id: r.id,
                    key_value: r.key_value,
                    criado_por: r.criado_por,
                    usado_por: r.usado_por,
                    usado_em: r.usado_em,
                    ativo: Boolean(r.ativo),
                    data_criacao: r.data_criacao,
                    expira_em: r.expira_em,
                    uso_maximo: r.uso_maximo,
                    usos_atuais: r.usos_atuais
                })));
            });
        });
    }

    async revogar_keys_por_usuario(email) {
        const db = this.getConnection();
        return new Promise((resolve, reject) => {
            db.run('UPDATE registration_keys SET ativo = 0 WHERE usado_por = ?', [email], function(err) {
                db.close();
                if (err) reject({sucesso: false, erro: err.message});
                else resolve({sucesso: true, revogadas: this.changes});
            });
        });
    }
}

module.exports = Database;

