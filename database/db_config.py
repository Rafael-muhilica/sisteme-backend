import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'sistema.db')

def criar_tabelas():
    """Cria as tabelas no banco SQLite"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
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
    print("✓ Banco de dados criado com sucesso!")

# Executar ao importar
criar_tabelas()