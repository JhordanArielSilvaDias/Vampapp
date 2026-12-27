from datetime import date
from decimal import Decimal, InvalidOperation
from data_base import conexao, insert, delete, saldo


def consultar(sql, params=()):
    conn = conexao()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(sql, params)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()


def categorias():
    return consultar("SELECT id, nome FROM categoria ORDER BY nome")


def extrato(busca="", tipo="Todos"):
    sql = """SELECT e.id, e.data_movimentacao, e.descricao, e.tipo, e.valor,
                    e.forma_pagamento, c.nome AS categoria
             FROM extrato e JOIN categoria c ON c.id=e.categoria_id WHERE 1=1"""
    params = []
    if busca.strip():
        sql += " AND (e.descricao LIKE %s OR c.nome LIKE %s)"
        params += [f"%{busca.strip()}%"] * 2
    if tipo in ("ENTRADA", "SAIDA"):
        sql += " AND e.tipo=%s"
        params.append(tipo)
    sql += " ORDER BY e.data_movimentacao DESC, e.id DESC"
    return consultar(sql, tuple(params))


def resumo():
    rows = consultar("""SELECT
        COALESCE(SUM(CASE WHEN tipo='ENTRADA' THEN valor ELSE 0 END),0) entradas,
        COALESCE(SUM(CASE WHEN tipo='SAIDA' THEN valor ELSE 0 END),0) saidas
        FROM extrato""")
    return {"saldo": saldo() or Decimal("0"), **rows[0]}


def dinheiro(valor):
    texto = f"{Decimal(valor):,.2f}"
    return "R$ " + texto.replace(",", "#").replace(".", ",").replace("#", ".")


def registrar(valor, tipo, categoria_id, descricao, data_texto, pagamento):
    try:
        quantia = Decimal(valor.strip().replace(".", "").replace(",", ".")) if "," in valor else Decimal(valor.strip())
    except (InvalidOperation, ValueError):
        raise ValueError("Informe um valor válido, como 25,90.")
    if not quantia.is_finite() or quantia <= 0 or quantia > Decimal("9999999.99"):
        raise ValueError("O valor deve ser positivo e caber no campo DECIMAL(9,2).")
    if quantia.as_tuple().exponent < -2:
        raise ValueError("Use no máximo duas casas decimais.")
    if tipo not in ("ENTRADA", "SAIDA"):
        raise ValueError("Selecione entrada ou saída.")
    if not any(c["id"] == categoria_id for c in categorias()):
        raise ValueError("Selecione uma categoria válida.")
    try:
        data = date.fromisoformat(data_texto)
    except ValueError:
        raise ValueError("Data inválida. Use AAAA-MM-DD.")
    if not pagamento or len(pagamento) > 30 or len(descricao) > 255:
        raise ValueError("Verifique a descrição e a forma de pagamento.")
    # Compatível com a função insert() atual. Dados são validados antes da montagem.
    # Ainda é recomendável migrar insert() para parâmetros SQL futuramente.
    def literal(s):
        return "'" + s.replace("'", "''") + "'"
    values = ", ".join([str(quantia), literal(tipo), str(int(categoria_id)),
                         literal(descricao), literal(data.isoformat()), literal(pagamento)])
    insert("extrato", "valor, tipo, categoria_id, descricao, data_movimentacao, forma_pagamento", values)


def excluir_movimentacao(identificador):
    # O delete() existente usa interpolação: aceitar somente inteiro positivo.
    ident = int(identificador)
    if ident <= 0:
        raise ValueError("ID inválido")
    delete("extrato", ident)


def cadastrar_categoria(nome):
    nome = nome.strip()
    if not nome or len(nome) > 50:
        raise ValueError("Nome deve ter entre 1 e 50 caracteres.")
    # Inserção parametrizada diretamente para evitar interpolar nomes digitados.
    conn = conexao()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO categoria (nome) VALUES (%s)", (nome,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()
