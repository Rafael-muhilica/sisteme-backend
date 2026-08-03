from flask import Flask, request, jsonify
from flask_cors import CORS
from config import Config
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import os

app = Flask(__name__)
CORS(app)
config = Config()


def get_db_connection():
    """Conecta ao SQLite"""
    db_path = os.path.join(os.path.dirname(__file__), '..', 'database', 'sistema.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Permite acessar colunas por nome
    return conn


def init_db():
    """Garante que a tabela 'usuarios' existe antes do servidor aceitar pedidos"""
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            telefone TEXT,
            sexo TEXT,
            senha TEXT NOT NULL,
            data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

# Rota de Cadastro
@app.route('/api/cadastro', methods=['POST'])
def cadastro():
    try:
        data = request.json
        nome = data.get('nome')
        email = data.get('email')
        telefone = data.get('telefone')
        sexo = data.get('sexo')
        senha = data.get('senha')
        
        # Criptografar senha
        senha_hash = generate_password_hash(senha)
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO usuarios (nome, email, telefone, sexo, senha)
            VALUES (?, ?, ?, ?, ?)
        """, (nome, email, telefone, sexo, senha_hash))
        
        conn.commit()
        
        # Pegar o ID do usuário criado
        user_id = cursor.lastrowid
        
        cursor.execute("SELECT * FROM usuarios WHERE id = ?", (user_id,))
        usuario = cursor.fetchone()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Usuário cadastrado com sucesso!',
            'usuario': {
                'id': usuario['id'],
                'nome': usuario['nome'],
                'email': usuario['email'],
                'telefone': usuario['telefone'],
                'sexo': usuario['sexo'],
                'data_criacao': usuario['data_criacao']
            }
        }), 201
        
    except sqlite3.IntegrityError:
        return jsonify({
            'success': False,
            'message': 'Email já cadastrado!'
        }), 400
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro: {str(e)}'
        }), 500

# Rota de Login
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.json
        email = data.get('email')
        senha = data.get('senha')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM usuarios WHERE email = ?
        """, (email,))
        
        usuario = cursor.fetchone()
        conn.close()
        
        if usuario and check_password_hash(usuario['senha'], senha):
            return jsonify({
                'success': True,
                'message': 'Login realizado com sucesso!',
                'usuario': {
                    'id': usuario['id'],
                    'nome': usuario['nome'],
                    'email': usuario['email'],
                    'telefone': usuario['telefone'],
                    'sexo': usuario['sexo'],
                    'data_criacao': usuario['data_criacao']
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Email ou senha incorretos!'
            }), 401
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro: {str(e)}'
        }), 500

# Rota para buscar dados do usuário (Dashboard)
@app.route('/api/usuario/<int:user_id>', methods=['GET'])
def get_usuario(user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT * FROM usuarios WHERE id = ?", (user_id,))
        usuario = cursor.fetchone()
        conn.close()
        
        if usuario:
            return jsonify({
                'success': True,
                'usuario': {
                    'id': usuario['id'],
                    'nome': usuario['nome'],
                    'email': usuario['email'],
                    'telefone': usuario['telefone'],
                    'sexo': usuario['sexo'],
                    'data_criacao': usuario['data_criacao']
                }
            }), 200
        else:
            return jsonify({
                'success': False,
                'message': 'Usuário não encontrado!'
            }), 404
            
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Erro: {str(e)}'
        }), 500

if __name__ == '__main__':
    init_db()
    print("🚀 Servidor Flask iniciado em http://localhost:5000")
    app.run(debug=True, port=5000)
else:
    # Garante a tabela também quando o app é importado (ex: gunicorn, testes)
    init_db()
