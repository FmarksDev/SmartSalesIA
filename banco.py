

import sqlite3

conexao = sqlite3.connect("smartsales.db")

cursor = conexao.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS vendas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    produto TEXT NOT NULL,
    valor REAL NOT NULL,
    quantidade INTEGER NOT NULL
)
""")

conexao.commit()
conexao.close()

print("Banco de dados criado com sucesso!")
