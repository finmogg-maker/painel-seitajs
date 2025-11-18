from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from database import Database
from osint_tools import OSINTTools
from auth_system import criar_conta, fazer_login, fazer_logout, is_authenticated, get_user_info, alterar_senha
from middleware import log_request, is_admin, has_permission, get_client_ip
import json
import os
import secrets
from datetime import datetime
from functools import wraps

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = os.getenv('SECRET_KEY', secrets.token_hex(16))

# Configurar sessões permanentes para manter login após reiniciar
app.config['PERMANENT_SESSION_LIFETIME'] = 2592000  # 30 dias em segundos
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = os.getenv('FLASK_ENV') == 'production'  # HTTPS em produção
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

db = Database()
osint = OSINTTools()

# Middleware para capturar IPs em todas as requisições e manter sessões
@app.before_request
def before_request():
    log_request()
    # Tornar todas as sessões existentes permanentes
    if 'user' in session:
        session.permanent = True

# Health check endpoint para serviços de hospedagem (Render, Railway, etc.)
@app.route('/health')
@app.route('/healthz')
@app.route('/ping')
def health_check():
    """Endpoint de health check para monitoramento"""
    return jsonify({'status': 'ok', 'service': 'OSINT Tool'}), 200

@app.route('/')
def index():
    """Página principal"""
    # Tratar requisições HEAD (health checks)
    if request.method == 'HEAD':
        return '', 200
    if not is_authenticated():
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'HEAD'])
def login():
    """Página de login"""
    # Tratar requisições HEAD (health checks)
    if request.method == 'HEAD':
        return '', 200
    if is_authenticated():
        return redirect(url_for('index'))
    return render_template('login.html')

@app.route('/api/auth/register', methods=['POST'])
def register():
    """API para criar conta"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        nome = data.get('nome', '').strip()
        senha = data.get('senha', '').strip()
        registration_key = data.get('registration_key', '').strip()
        
        if not email or not nome or not senha:
            return jsonify({'sucesso': False, 'erro': 'All fields are required'}), 400
        
        if len(senha) < 6:
            return jsonify({'sucesso': False, 'erro': 'Password must be at least 6 characters'}), 400
        
        if not registration_key:
            return jsonify({'sucesso': False, 'erro': 'Registration key is required'}), 400
        
        resultado = criar_conta(email, nome, senha, registration_key)
        
        if resultado.get('sucesso'):
            # Fazer login automático após registro
            login_result = fazer_login(email, senha)
            if login_result.get('sucesso'):
                return jsonify({'sucesso': True, 'mensagem': 'Account created successfully'}), 200
            return jsonify({'sucesso': True, 'mensagem': 'Account created. Please login.'}), 200
        else:
            return jsonify(resultado), 400
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login_api():
    """API para fazer login"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        senha = data.get('senha', '').strip()
        
        if not email or not senha:
            return jsonify({'sucesso': False, 'erro': 'Email and password are required'}), 400
        
        resultado = fazer_login(email, senha)
        
        if resultado.get('sucesso'):
            return jsonify({'sucesso': True, 'mensagem': 'Login successful'}), 200
        else:
            return jsonify(resultado), 401
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/api/buscar/nome', methods=['POST'])
def buscar_nome():
    """API para buscar por nome"""
    try:
        data = request.get_json()
        nome = data.get('nome', '').strip()
        fonte_preferida = data.get('fonte', None)  # 'api' ou 'osint'
        
        if not nome:
            return jsonify({'erro': 'Nome não fornecido'}), 400
        
        # Validar fonte se fornecida
        if fonte_preferida and fonte_preferida not in ['api', 'osint']:
            return jsonify({'erro': 'Fonte inválida. Use "api" ou "osint".'}), 400
        
        # Realizar busca OSINT com fonte preferida
        resultado = osint.buscar_nome(nome, fonte_preferida)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_busca_nome(
                nome=nome,
                resultado=fonte.get('resultado', ''),
                fonte=fonte.get('nome', ''),
                tipo_busca='nome'
            )
            db.salvar_historico(
                tipo_busca='nome',
                termo_busca=nome,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/processo', methods=['POST'])
def buscar_processo():
    """API para buscar por processo"""
    try:
        data = request.get_json()
        numero_processo = data.get('numero_processo', '').strip()
        
        if not numero_processo:
            return jsonify({'erro': 'Número do processo não fornecido'}), 400
        
        # Validar formato
        if not osint.validar_processo(numero_processo):
            return jsonify({'erro': 'Formato de processo inválido'}), 400
        
        # Realizar busca OSINT
        resultado = osint.buscar_processo(numero_processo)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_busca_processo(
                numero_processo=numero_processo,
                resultado=fonte.get('resultado', ''),
                fonte=fonte.get('nome', ''),
                status=resultado.get('status', 'pendente')
            )
            db.salvar_historico(
                tipo_busca='processo',
                termo_busca=numero_processo,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/foto', methods=['POST'])
def buscar_foto():
    """API para buscar por foto"""
    try:
        data = request.get_json()
        termo_busca = data.get('termo_busca', '').strip()
        url_imagem = data.get('url_imagem', '').strip()
        
        if not termo_busca:
            return jsonify({'erro': 'Termo de busca não fornecido'}), 400
        
        # Realizar busca OSINT
        resultado = osint.buscar_foto(termo_busca, url_imagem if url_imagem else None)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_busca_foto(
                termo_busca=termo_busca,
                url_imagem=url_imagem if url_imagem else '',
                resultado=fonte.get('resultado', ''),
                fonte=fonte.get('nome', ''),
                hash_imagem=resultado.get('hash_imagem', '')
            )
            db.salvar_historico(
                tipo_busca='foto',
                termo_busca=termo_busca,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/cpf', methods=['POST'])
def buscar_cpf():
    """API para buscar por CPF"""
    try:
        data = request.get_json()
        cpf = data.get('cpf', '').strip()
        fonte_preferida = data.get('fonte', None)  # 'cpfhub' ou 'sus'
        
        if not cpf:
            return jsonify({'erro': 'CPF não fornecido'}), 400
        
        # Validar fonte se fornecida
        if fonte_preferida and fonte_preferida not in ['cpfhub', 'sus', 'grabbertool']:
            return jsonify({'erro': 'Fonte inválida. Use "cpfhub", "sus" ou "grabbertool".'}), 400
        
        # Realizar busca OSINT com fonte preferida
        resultado = osint.buscar_cpf(cpf, fonte_preferida)
        
        # Se houver erro na validação
        if resultado.get('erro'):
            return jsonify(resultado), 400
        
        # Salvar no banco de dados
        cpf_limpo = resultado.get('cpf_limpo', '')
        cpf_formatado = resultado.get('cpf', '')
        informacoes = json.dumps(resultado.get('informacoes', {}), ensure_ascii=False)
        
        for fonte in resultado.get('fontes', []):
            db.salvar_busca_cpf(
                cpf=cpf_limpo,
                cpf_formatado=cpf_formatado,
                resultado=fonte.get('resultado', ''),
                fonte=fonte.get('nome', ''),
                informacoes=informacoes,
                status=resultado.get('status', 'encontrado')
            )
            db.salvar_historico(
                tipo_busca='cpf',
                termo_busca=cpf_formatado,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/email', methods=['POST'])
def buscar_email():
    """API para buscar por email"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({'erro': 'Email não fornecido'}), 400
        
        # Realizar busca OSINT
        resultado = osint.buscar_email(email)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_historico(
                tipo_busca='email',
                termo_busca=email,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/telefone', methods=['POST'])
def buscar_telefone():
    """API para buscar por telefone"""
    try:
        data = request.get_json()
        telefone = data.get('telefone', '').strip()
        
        if not telefone:
            return jsonify({'erro': 'Telefone não fornecido'}), 400
        
        # Realizar busca OSINT
        resultado = osint.buscar_telefone(telefone)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_historico(
                tipo_busca='telefone',
                termo_busca=telefone,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/username', methods=['POST'])
def buscar_username():
    """API para buscar username"""
    try:
        data = request.get_json()
        username = data.get('username', '').strip()
        
        if not username:
            return jsonify({'erro': 'Username não fornecido'}), 400
        
        # Realizar busca OSINT
        resultado = osint.buscar_username(username)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_historico(
                tipo_busca='username',
                termo_busca=username,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/dominio', methods=['POST'])
def buscar_dominio():
    """API para buscar domínio/IP"""
    try:
        data = request.get_json()
        dominio_ip = data.get('dominio_ip', '').strip()
        
        if not dominio_ip:
            return jsonify({'erro': 'Domínio ou IP não fornecido'}), 400
        
        # Realizar busca OSINT
        resultado = osint.buscar_dominio_ip(dominio_ip)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_historico(
                tipo_busca='dominio',
                termo_busca=dominio_ip,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/veiculo', methods=['POST'])
def buscar_veiculo():
    """API para buscar por placa"""
    try:
        data = request.get_json()
        placa = data.get('placa', '').strip()
        
        if not placa:
            return jsonify({'erro': 'Placa não fornecida'}), 400
        
        # Realizar busca OSINT
        resultado = osint.buscar_veiculo(placa)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_historico(
                tipo_busca='veiculo',
                termo_busca=placa,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/endereco', methods=['POST'])
def buscar_endereco():
    """API para buscar por endereço"""
    try:
        data = request.get_json()
        endereco = data.get('endereco', '').strip()
        
        if not endereco:
            return jsonify({'erro': 'Endereço não fornecido'}), 400
        
        # Realizar busca OSINT
        resultado = osint.buscar_endereco(endereco)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_historico(
                tipo_busca='endereco',
                termo_busca=endereco,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/buscar/vazamentos', methods=['POST'])
def verificar_vazamentos():
    """API para verificar vazamentos de dados"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        
        if not email:
            return jsonify({'erro': 'Email não fornecido'}), 400
        
        # Realizar busca OSINT
        resultado = osint.verificar_vazamentos(email)
        
        # Salvar no banco de dados
        for fonte in resultado.get('fontes', []):
            db.salvar_historico(
                tipo_busca='vazamentos',
                termo_busca=email,
                resultado=json.dumps(resultado, ensure_ascii=False)
            )
        
        return jsonify(resultado), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/historico', methods=['GET'])
def obter_historico():
    """API para obter histórico de buscas"""
    try:
        tipo = request.args.get('tipo', '')
        termo = request.args.get('termo', '')
        
        if tipo == 'nome' and termo:
            historico = db.buscar_historico_nome(termo)
        elif tipo == 'processo' and termo:
            historico = db.buscar_historico_processo(termo)
        elif tipo == 'foto' and termo:
            historico = db.buscar_historico_foto(termo)
        else:
            historico = db.obter_todas_buscas()
        
        return jsonify(historico), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/estatisticas', methods=['GET'])
def obter_estatisticas():
    """API para obter estatísticas do banco de dados"""
    try:
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Contar buscas por tipo
        cursor.execute('SELECT COUNT(*) FROM nome_buscas')
        total_nomes = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM processo_buscas')
        total_processos = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM foto_buscas')
        total_fotos = cursor.fetchone()[0]
        
        conn.close()
        
        return jsonify({
            'total_nomes': total_nomes,
            'total_processos': total_processos,
            'total_fotos': total_fotos,
            'total_geral': total_nomes + total_processos + total_fotos
        }), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """Logout user"""
    fazer_logout()
    return jsonify({'sucesso': True}), 200

@app.route('/api/auth/change-password', methods=['POST'])
def change_password():
    """API para alterar senha"""
    try:
        if not is_authenticated():
            return jsonify({'sucesso': False, 'erro': 'Authentication required'}), 401
        
        user = get_user_info()
        email = user.get('email')
        
        data = request.get_json()
        senha_atual = data.get('senha_atual', '').strip()
        nova_senha = data.get('nova_senha', '').strip()
        confirmar_senha = data.get('confirmar_senha', '').strip()
        
        if not senha_atual or not nova_senha or not confirmar_senha:
            return jsonify({'sucesso': False, 'erro': 'All fields are required'}), 400
        
        if nova_senha != confirmar_senha:
            return jsonify({'sucesso': False, 'erro': 'New passwords do not match'}), 400
        
        resultado = alterar_senha(email, senha_atual, nova_senha)
        
        if resultado.get('sucesso'):
            return jsonify(resultado), 200
        else:
            return jsonify(resultado), 400
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/api/user/profile', methods=['GET'])
def user_profile():
    """Get user profile information"""
    try:
        if is_authenticated():
            user = get_user_info()
            user_id = user.get('id')
            email = user.get('email')
            
            # Get user info from database
            usuario = db.obter_usuario_por_email(email)
            permissao = usuario.get('permissao', 'user') if usuario else 'user'
            profile_picture = usuario.get('profile_picture') if usuario else None
            
            # Get user statistics from database
            conn = db.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT COUNT(*) FROM nome_buscas WHERE fonte LIKE ?', (f'%{user_id}%',))
            name_searches = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM processo_buscas WHERE fonte LIKE ?', (f'%{user_id}%',))
            process_searches = cursor.fetchone()[0]
            
            cursor.execute('SELECT COUNT(*) FROM foto_buscas WHERE fonte LIKE ?', (f'%{user_id}%',))
            photo_searches = cursor.fetchone()[0]
            
            conn.close()
            
            return jsonify({
                'authenticated': True,
                'name': user.get('name'),
                'email': email,
                'permissao': permissao,
                'is_admin': is_admin(email),
                'profile_picture': profile_picture,
                'stats': {
                    'name_searches': name_searches,
                    'process_searches': process_searches,
                    'photo_searches': photo_searches
                }
            }), 200
        else:
            return jsonify({'authenticated': False}), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/user/profile/name', methods=['POST'])
def update_user_name():
    """Update user name"""
    try:
        if not is_authenticated():
            return jsonify({'sucesso': False, 'erro': 'Not authenticated'}), 401
        
        user = get_user_info()
        email = user.get('email')
        data = request.get_json()
        nome = data.get('nome', '').strip()
        
        if not nome:
            return jsonify({'sucesso': False, 'erro': 'Name is required'}), 400
        
        resultado = db.atualizar_nome_usuario(email, nome)
        
        if resultado.get('sucesso'):
            # Atualizar sessão
            session['user']['name'] = nome
            return jsonify({'sucesso': True, 'nome': nome}), 200
        else:
            return jsonify({'sucesso': False, 'erro': resultado.get('erro', 'Error updating name')}), 500
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/api/user/profile/photo', methods=['POST'])
def upload_profile_photo():
    """Upload profile photo"""
    try:
        if not is_authenticated():
            return jsonify({'sucesso': False, 'erro': 'Not authenticated'}), 401
        
        user = get_user_info()
        email = user.get('email')
        
        if 'photo' not in request.files:
            return jsonify({'sucesso': False, 'erro': 'No photo provided'}), 400
        
        file = request.files['photo']
        
        if file.filename == '':
            return jsonify({'sucesso': False, 'erro': 'No file selected'}), 400
        
        # Validar tipo de arquivo
        if not file.filename.lower().endswith(('.png', '.jpg', '.jpeg', '.gif', '.webp')):
            return jsonify({'sucesso': False, 'erro': 'Invalid file type. Only images are allowed.'}), 400
        
        # Converter imagem para base64 para armazenar no banco
        import base64
        file_data = file.read()
        file_base64 = base64.b64encode(file_data).decode('utf-8')
        photo_url = f"data:image/{file.filename.split('.')[-1]};base64,{file_base64}"
        
        resultado = db.atualizar_foto_perfil(email, photo_url)
        
        if resultado.get('sucesso'):
            return jsonify({'sucesso': True, 'profile_picture': photo_url}), 200
        else:
            return jsonify({'sucesso': False, 'erro': resultado.get('erro', 'Error uploading photo')}), 500
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/api/user/profile/photo', methods=['DELETE'])
def delete_profile_photo():
    """Delete profile photo"""
    try:
        if not is_authenticated():
            return jsonify({'sucesso': False, 'erro': 'Not authenticated'}), 401
        
        user = get_user_info()
        email = user.get('email')
        
        resultado = db.remover_foto_perfil(email)
        
        if resultado.get('sucesso'):
            return jsonify({'sucesso': True}), 200
        else:
            return jsonify({'sucesso': False, 'erro': resultado.get('erro', 'Error removing photo')}), 500
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/api/user/password', methods=['POST'])
def update_password():
    """Update user password"""
    try:
        if not is_authenticated():
            return jsonify({'sucesso': False, 'erro': 'Not authenticated'}), 401
        
        user = get_user_info()
        email = user.get('email')
        data = request.get_json()
        senha_atual = data.get('senha_atual', '').strip()
        nova_senha = data.get('nova_senha', '').strip()
        
        if not senha_atual or not nova_senha:
            return jsonify({'sucesso': False, 'erro': 'Current password and new password are required'}), 400
        
        resultado = alterar_senha(email, senha_atual, nova_senha)
        
        if resultado.get('sucesso'):
            return jsonify({'sucesso': True, 'mensagem': resultado.get('mensagem', 'Password changed successfully')}), 200
        else:
            return jsonify({'sucesso': False, 'erro': resultado.get('erro', 'Error changing password')}), 400
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/api/user/key', methods=['GET'])
def get_user_key():
    """Get active registration key for current user"""
    try:
        if not is_authenticated():
            return jsonify({'sucesso': False, 'erro': 'Not authenticated'}), 401
        
        user = get_user_info()
        email = user.get('email')
        
        # Buscar todas as keys do usuário
        keys = db.obter_keys_por_usuario(email)
        
        # Se não encontrou nenhuma key, retornar sem key
        if not keys or len(keys) == 0:
            return jsonify({'sucesso': False, 'key': None}), 200
        
        # Encontrar a key ativa mais recente
        active_key = None
        from datetime import datetime
        import logging
        
        for key in keys:
            # Verificar se a key está ativa
            # SQLite retorna 0 ou 1, Python pode converter para bool
            key_ativo = key.get('ativo')
            
            # Verificação mais robusta: aceitar qualquer valor truthy
            if key_ativo in (False, 0, None, '0', 'false', 'False'):
                continue
            
            # Converter para bool se necessário
            if isinstance(key_ativo, (int, str)) and key_ativo not in (0, '0', False, 'false', 'False'):
                key_ativo = True
            
            if not key_ativo:
                continue
            
            # Verificar se é lifetime key (sem expiração)
            # expira_em pode ser None, string vazia, ou None do SQLite
            expira_em = key.get('expira_em')
            
            # Verificação mais robusta de lifetime
            is_lifetime = False
            if expira_em is None:
                is_lifetime = True
            elif isinstance(expira_em, str):
                expira_em_clean = expira_em.strip().lower()
                if expira_em_clean in ('', 'none', 'null', 'null', 'none'):
                    is_lifetime = True
            elif not expira_em:  # Caso seja uma string vazia ou outro valor falsy
                is_lifetime = True
            
            # Lifetime key - sempre priorizar e retornar imediatamente
            if is_lifetime:
                active_key = key
                break  # Lifetime sempre tem prioridade absoluta
            
            # Se tem expiração, verificar se ainda não expirou
            if expira_em and not is_lifetime:
                try:
                    # Tentar diferentes formatos de data
                    if isinstance(expira_em, str):
                        if 'T' in expira_em:
                            exp_date = datetime.fromisoformat(expira_em.replace('Z', '+00:00'))
                        else:
                            exp_date = datetime.strptime(expira_em, '%Y-%m-%d %H:%M:%S')
                    else:
                        exp_date = expira_em
                    
                    # Se não expirou ainda
                    if datetime.now() <= exp_date:
                        # Se ainda não temos uma key ou esta é mais recente
                        if not active_key:
                            active_key = key
                        else:
                            # Comparar datas de uso para pegar a mais recente
                            key_used = key.get('usado_em')
                            active_used = active_key.get('usado_em')
                            
                            # Se esta key foi usada mais recentemente, usar ela
                            if key_used and active_used:
                                try:
                                    if isinstance(key_used, str):
                                        key_used_dt = datetime.fromisoformat(key_used.replace('Z', '+00:00')) if 'T' in key_used else datetime.strptime(key_used, '%Y-%m-%d %H:%M:%S')
                                    else:
                                        key_used_dt = key_used
                                    
                                    if isinstance(active_used, str):
                                        active_used_dt = datetime.fromisoformat(active_used.replace('Z', '+00:00')) if 'T' in active_used else datetime.strptime(active_used, '%Y-%m-%d %H:%M:%S')
                                    else:
                                        active_used_dt = active_used
                                    
                                    if key_used_dt > active_used_dt:
                                        active_key = key
                                except:
                                    # Se der erro na comparação, manter a atual
                                    pass
                            elif key_used and not active_used:
                                # Se esta tem data de uso e a atual não, usar esta
                                active_key = key
                except Exception as e:
                    # Se não conseguir fazer parse da data, ignorar esta key
                    continue
        
        # Se não encontrou nenhuma key ativa, tentar retornar a primeira key ativa mesmo assim (fallback)
        if not active_key and len(keys) > 0:
            # Tentar encontrar qualquer key que esteja marcada como ativa
            for key in keys:
                key_ativo = key.get('ativo')
                if key_ativo and key_ativo not in (False, 0, None, '0', 'false', 'False'):
                    # Se chegou aqui e não foi selecionada, pode ser um problema de verificação de expiração
                    # Retornar esta key de qualquer forma se estiver ativa
                    active_key = key
                    break
            
            # Se ainda não encontrou, retornar debug info
            if not active_key:
                debug_keys = []
                for k in keys[:3]:
                    exp = k.get('expira_em')
                    key_ativo_val = k.get('ativo')
                    debug_keys.append({
                        'ativo': key_ativo_val,
                        'ativo_type': type(key_ativo_val).__name__,
                        'ativo_bool': bool(key_ativo_val),
                        'ativo_check': key_ativo_val not in (False, 0, None, '0', 'false', 'False'),
                        'expira_em': str(exp) if exp else 'None',
                        'expira_em_type': type(exp).__name__ if exp else 'NoneType',
                        'expira_em_check': not exp or str(exp).strip().lower() in ('', 'none', 'null'),
                        'usado_em': str(k.get('usado_em')) if k.get('usado_em') else 'None',
                        'key_value': str(k.get('key_value', ''))[:20] + '...' if k.get('key_value') else 'None'
                    })
                return jsonify({
                    'sucesso': False, 
                    'key': None,
                    'debug': {
                        'keys_found': len(keys),
                        'keys': debug_keys
                    }
                }), 200
        
        if not active_key:
            return jsonify({'sucesso': False, 'key': None}), 200
        
        return jsonify({
            'sucesso': True,
            'key': {
                'expira_em': active_key.get('expira_em'),
                'usado_em': active_key.get('usado_em'),
                'data_criacao': active_key.get('data_criacao'),
                'ativo': active_key.get('ativo')
            }
        }), 200
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

@app.route('/api/user/activate-key', methods=['POST'])
def activate_user_key():
    """Activate a registration key for current user"""
    try:
        if not is_authenticated():
            return jsonify({'sucesso': False, 'erro': 'Not authenticated'}), 401
        
        user = get_user_info()
        email = user.get('email')
        data = request.get_json()
        key_value = data.get('key_value', '').strip()
        
        if not key_value:
            return jsonify({'sucesso': False, 'erro': 'Registration key is required'}), 400
        
        # Validar a key
        validacao = db.validar_registration_key(key_value)
        
        if not validacao.get('valida'):
            return jsonify({'sucesso': False, 'erro': validacao.get('erro', 'Invalid registration key')}), 400
        
        # Verificar se o usuário já usou esta key
        keys_do_usuario = db.obter_keys_por_usuario(email)
        for key in keys_do_usuario:
            if key.get('key_value') == key_value:
                return jsonify({'sucesso': False, 'erro': 'Você já ativou esta key anteriormente'}), 400
        
        # Ativar a key para o usuário
        resultado = db.usar_registration_key(key_value, email)
        
        if resultado.get('sucesso'):
            return jsonify({'sucesso': True, 'mensagem': 'Key activated successfully'}), 200
        else:
            return jsonify({'sucesso': False, 'erro': resultado.get('erro', 'Error activating key')}), 500
    except Exception as e:
        return jsonify({'sucesso': False, 'erro': str(e)}), 500

# Admin routes
def admin_required(f):
    """Decorator para rotas que requerem admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated():
            return jsonify({'erro': 'Authentication required'}), 401
        
        user = get_user_info()
        if not is_admin(user.get('email')):
            return jsonify({'erro': 'Admin access required'}), 403
        
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin', methods=['GET', 'HEAD'])
def admin_panel():
    """Admin panel page"""
    # Tratar requisições HEAD (health checks)
    if request.method == 'HEAD':
        return '', 200
    if not is_authenticated():
        return redirect(url_for('index'))
    
    user = get_user_info()
    if not is_admin(user.get('email')):
        return redirect(url_for('index'))
    
    return render_template('admin.html')

@app.route('/api/admin/ips', methods=['GET'])
@admin_required
def admin_get_ips():
    """Get IP logs"""
    try:
        limite = request.args.get('limit', 100, type=int)
        ips = db.obter_ips_recentes(limite)
        return jsonify(ips), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/admin/ips/stats', methods=['GET'])
@admin_required
def admin_ip_stats():
    """Get IP statistics"""
    try:
        stats = db.obter_estatisticas_ips()
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/admin/usuarios', methods=['GET'])
@admin_required
def admin_get_usuarios():
    """Get all users"""
    try:
        usuarios = db.listar_usuarios()
        return jsonify(usuarios), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/admin/usuarios/permissao', methods=['POST'])
@admin_required
def admin_update_permissao():
    """Update user permission"""
    try:
        data = request.get_json()
        email = data.get('email', '').strip()
        permissao = data.get('permissao', '').strip()
        
        if not email or not permissao:
            return jsonify({'erro': 'Email and permission required'}), 400
        
        if permissao not in ['user', 'member', 'moderator', 'admin']:
            return jsonify({'erro': 'Invalid permission'}), 400
        
        user = get_user_info()
        resultado = db.atualizar_permissao(email, permissao, user.get('email'))
        
        if resultado.get('sucesso'):
            return jsonify({'sucesso': True, 'mensagem': f'Permission updated to {permissao}'}), 200
        else:
            return jsonify({'erro': resultado.get('erro', 'Error updating permission')}), 500
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/admin/registration-keys', methods=['GET'])
@admin_required
def admin_get_registration_keys():
    """Get all registration keys"""
    try:
        keys = db.listar_registration_keys()
        return jsonify(keys), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/admin/registration-keys', methods=['POST'])
@admin_required
def admin_create_registration_key():
    """Create a new registration key"""
    try:
        user = get_user_info()
        data = request.get_json()
        expira_em = data.get('expira_em', None)
        uso_maximo = data.get('uso_maximo', 1)
        
        if uso_maximo < 1:
            uso_maximo = 1
        
        resultado = db.criar_registration_key(
            criado_por=user.get('email'),
            expira_em=expira_em,
            uso_maximo=uso_maximo
        )
        
        if resultado.get('sucesso'):
            return jsonify(resultado), 200
        else:
            return jsonify({'erro': resultado.get('erro', 'Error creating key')}), 500
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/admin/registration-keys/revoke', methods=['POST'])
@admin_required
def admin_revoke_registration_key():
    """Revoke a registration key"""
    try:
        data = request.get_json()
        key_value = data.get('key_value', '').strip()
        
        if not key_value:
            return jsonify({'erro': 'Key value required'}), 400
        
        resultado = db.revogar_registration_key(key_value)
        
        if resultado.get('sucesso'):
            return jsonify({'sucesso': True, 'mensagem': 'Key revoked successfully'}), 200
        else:
            return jsonify({'erro': resultado.get('erro', 'Error revoking key')}), 500
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/admin/usuarios/<email>/keys', methods=['GET'])
@admin_required
def admin_get_user_keys(email):
    """Get registration keys used by a specific user"""
    try:
        keys = db.obter_keys_por_usuario(email)
        return jsonify(keys), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/admin/usuarios/<email>/keys/revoke', methods=['POST'])
@admin_required
def admin_revoke_user_keys(email):
    """Revoke all registration keys used by a specific user"""
    try:
        resultado = db.revogar_keys_por_usuario(email)
        
        if resultado.get('sucesso'):
            return jsonify({
                'sucesso': True,
                'mensagem': f'Successfully revoked {resultado.get("revogadas", 0)} key(s)',
                'revogadas': resultado.get('revogadas', 0)
            }), 200
        else:
            return jsonify({'erro': resultado.get('erro', 'Error revoking keys')}), 500
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("Seita Research starting...")
    port = int(os.environ.get('PORT', 5000))
    print(f"Access: http://localhost:{port}")
    print("=" * 50)
    print("Default account created:")
    print("  Admin: finmogg@gmail.com / MOGG1212")
    print("=" * 50)
    # Em produção, debug deve ser False
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(debug=debug_mode, host='0.0.0.0', port=port)

