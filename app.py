import psycopg
from flask import Flask, jsonify, request

app = Flask(__name__)


def conectar_banco():
    return psycopg.connect(
        host="localhost",
        port=5432,
        dbname="grocery_list",
        user="postgres",
    )


@app.get("/")
def inicio():
    return "<h1>The Grocery List</h1>"


@app.post("/api/produtos")
def cadastrar_produto():
    nome = request.form.get("nome", "").strip()
    quantidade = request.form.get("quantidade") or "1"
    unidade = request.form.get("unidade") or None
    preco = request.form.get("preco") or None

    if not nome or len(nome) > 120:
        return jsonify(erro="Informe um nome de até 120 caracteres."), 400

    try:
        with conectar_banco() as conexao:
            produto = conexao.execute(
                """
                INSERT INTO public.produtos (nome, quantidade, unidade, preco)
                VALUES (%s, %s, %s, %s)
                RETURNING id
                """,
                (nome, quantidade, unidade, preco),
            ).fetchone()
    except (psycopg.DataError, psycopg.errors.CheckViolation):
        return jsonify(erro="Confira a quantidade, a unidade e o preço."), 400

    return jsonify(id=produto[0]), 201


@app.after_request
def permitir_live_server(resposta):
    if request.headers.get("Origin") == "http://127.0.0.1:5500":
        resposta.headers["Access-Control-Allow-Origin"] = "http://127.0.0.1:5500"
        resposta.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, OPTIONS"
        resposta.headers["Access-Control-Allow-Methods"] = (
            "GET, POST, PUT, DELETE, OPTIONS"
        )
    return resposta


@app.get("/api/produtos")
def listar_produtos():
    with conectar_banco() as conexao:
        registros = conexao.execute("""
            SELECT id, nome, quantidade, unidade, preco,
                   data_compra::text AS data_compra,
                   round(quantidade * preco, 2) AS total
            FROM public.produtos
            ORDER BY id
            """)
        colunas = [coluna.name for coluna in registros.description]
        produtos = [dict(zip(colunas, linha)) for linha in registros]

    return jsonify(produtos)


@app.put("/api/produtos/<int:produto_id>")
def editar_produto(produto_id):
    nome = request.form.get("nome", "").strip()
    quantidade = request.form.get("quantidade") or "1"
    unidade = request.form.get("unidade") or None
    preco = request.form.get("preco") or None
    data_compra = request.form.get("data_compra") or None

    if not nome or len(nome) > 120:
        return jsonify(erro="Informe um nome de até 120 caracteres."), 400

    try:
        with conectar_banco() as conexao:
            produto = conexao.execute(
                """
                UPDATE public.produtos
                SET nome = %s, quantidade = %s, unidade = %s,
                    preco = %s, data_compra = %s
                WHERE id = %s
                RETURNING id
                """,
                (nome, quantidade, unidade, preco, data_compra, produto_id),
            ).fetchone()
    except (psycopg.DataError, psycopg.errors.CheckViolation):
        return jsonify(erro="Confira a quantidade, a unidade, o preço e a data."), 400

    if produto is None:
        return jsonify(erro="Produto não encontrado."), 404

    return jsonify(id=produto[0])


@app.delete("/api/produtos/<int:produto_id>")
def excluir_produto(produto_id):
    with conectar_banco() as conexao:
        produto = conexao.execute(
            "DELETE FROM public.produtos WHERE id = %s RETURNING id",
            (produto_id,),
        ).fetchone()

    if produto is None:
        return jsonify(erro="Produto não encontrado."), 404

    return "", 204
