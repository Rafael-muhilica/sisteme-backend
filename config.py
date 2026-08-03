import os

class Config:
    DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'sistema.db')
    SECRET_KEY = 'minha-chave-secreta-123'
    DEBUG = True