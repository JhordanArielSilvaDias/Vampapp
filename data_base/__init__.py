import mysql.connector
def conexao():
    connection = mysql.connector.connect(
        database="",
        user="",
        password="",
        host="",
    )
    return connection

def insert(table, dados, values):
    connection = conexao()
    cursor = connection.cursor()
    cursor.execute("USE financa")
    slq = f'''
    insert into {table} ({dados})
    values ({values})'''
    cursor.execute(slq)
    connection.commit()
    connection.close()

def delete(table, iten_id ):
    connection = conexao()
    cursor = connection.cursor()
    cursor.execute("USE financa")
    slq = f'''
    delete from {table}
    where id = {iten_id}'''
    cursor.execute(slq)
    connection.commit()
    connection.close()

def saldo():
    connection = conexao()
    cursor = connection.cursor()
    cursor.execute("USE financa")
    sql ='''SELECT
    SUM(
        CASE
            WHEN tipo = 'ENTRADA' THEN valor
            WHEN tipo = 'SAIDA' THEN -valor
        END
    ) AS saldo
FROM extrato;'''
    cursor.execute(sql)
    resultado = cursor.fetchone()[0]
    cursor.close()
    connection.close()
    return resultado