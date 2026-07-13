from flask import Flask, request, jsonify
from dotenv import load_dotenv
import os
import requests
import psycopg as psycopg2

load_dotenv()
app = Flask(__name__)
app.url_map.strict_slashes = False

BOOKS_SERVICE_URL = "http://books_service:5001/books"
USERS_SERVICE_URL = "http://users_service:5002/users"


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('ORDERS_DB_HOST', 'db_orders'),
        dbname=os.environ.get('ORDERS_DB', 'orders_db'),
        user=os.environ.get('ORDERS_USER', 'orders_admin'),
        password=os.environ.get('ORDERS_PASSWORD', 'ClaveOrders2026')
    )


@app.route('/')
def home_orders_page():
    return jsonify({"service": "orders", "endpoints": ["/orders"]})


@app.route('/orders', methods=['GET', 'POST', 'PUT', 'DELETE'])
def main_orders_crud():
    data = request.get_json(silent=True) or {}

    if request.method == 'POST':
        if data.get('user_id') is None or data.get('book_id') is None:
            return jsonify({"error": "Faltan campos obligatorios: 'user_id' y 'book_id'"}), 400
        try:
            user_id = int(data['user_id'])
            book_id = int(data['book_id'])
        except (TypeError, ValueError):
            return jsonify({"error": "'user_id' y 'book_id' deben ser números"}), 400

        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('SELECT id FROM orders WHERE book_id = %s LIMIT 1;', (book_id,))
            existing = cur.fetchone()
            if existing:
                cur.close()
                conn.close()
                return jsonify({"error": "Ese libro ya fue asignado a otra orden"}), 409
            cur.execute('INSERT INTO orders (user_id, book_id) VALUES (%s, %s) RETURNING id;',
                        (user_id, book_id))
            order_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            return jsonify({"id": order_id, "message": "Orden registrada con éxito"}), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if request.method == 'PUT':
        if data.get('id') is None or data.get('user_id') is None or data.get('book_id') is None:
            return jsonify({"error": "Faltan campos obligatorios: 'id', 'user_id' y 'book_id'"}), 400
        try:
            order_id = int(data['id'])
            user_id = int(data['user_id'])
            book_id = int(data['book_id'])
        except (TypeError, ValueError):
            return jsonify({"error": "'id', 'user_id' y 'book_id' deben ser números"}), 400

        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('SELECT id FROM orders WHERE book_id = %s AND id <> %s LIMIT 1;', (book_id, order_id))
            existing = cur.fetchone()
            if existing:
                cur.close()
                conn.close()
                return jsonify({"error": "Ese libro ya fue asignado a otra orden"}), 409
            cur.execute('UPDATE orders SET user_id = %s, book_id = %s WHERE id = %s;',
                        (user_id, book_id, order_id))
            conn.commit()
            cur.close()
            conn.close()
            return jsonify({"message": "Orden actualizada con éxito"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if request.method == 'DELETE':
        if not data.get('id'):
            return jsonify({"error": "Falta 'id' para eliminar"}), 400
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('DELETE FROM orders WHERE id = %s;', (data['id'],))
            conn.commit()
            cur.close()
            conn.close()
            return jsonify({"message": "Orden eliminada correctamente"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT id, user_id, book_id FROM orders ORDER BY id ASC;')
        raw_orders = cur.fetchall()
        cur.close()
        conn.close()

        try:
            lista_libros = requests.get(BOOKS_SERVICE_URL, timeout=2).json()
            dict_libros = {b['id']: b for b in lista_libros if 'id' in b}
        except Exception:
            dict_libros = {}

        try:
            lista_usuarios = requests.get(USERS_SERVICE_URL, timeout=2).json()
            dict_usuarios = {u['id']: u for u in lista_usuarios if 'id' in u}
        except Exception:
            dict_usuarios = {}

        ordenes_detalladas = []
        for o in raw_orders:
            o_id, u_id, b_id = o
            ordenes_detalladas.append({
                "id": o_id,
                "user_id": u_id,
                "book_id": b_id,
                "usuario": dict_usuarios.get(u_id, {"id": u_id, "name": "No disponible", "email": ""}),
                "libro": dict_libros.get(b_id, {"id": b_id, "title": "No disponible", "author": ""})
            })
        return jsonify(ordenes_detalladas), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5003, debug=True)