from flask import Flask, request, jsonify
from dotenv import load_dotenv
import os
import psycopg as psycopg2

load_dotenv()
app = Flask(__name__)
app.url_map.strict_slashes = False


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('USERS_DB_HOST', 'db_users'),
        dbname=os.environ.get('USERS_DB', 'users_db'),
        user=os.environ.get('USERS_USER', 'users_admin'),
        password=os.environ.get('USERS_PASSWORD', 'ClaveUsuarios2026')
    )


@app.route('/')
def home_users_page():
    return jsonify({"service": "users", "endpoints": ["/users"]})


@app.route('/users', methods=['GET', 'POST', 'PUT', 'DELETE'])
def main_users_crud():
    data = request.get_json(silent=True) or {}

    if request.method == 'PUT':
        if not data.get('id') or 'name' not in data or 'email' not in data:
            return jsonify({"error": "Faltan campos: 'id', 'name' y 'email'"}), 400
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('UPDATE users SET name = %s, email = %s WHERE id = %s;', (data['name'], data['email'], data['id']))
            conn.commit()
            cur.close()
            conn.close()
            return jsonify({"message": f"Usuario {data['id']} actualizado"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if request.method == 'POST':
        if 'name' not in data or 'email' not in data:
            return jsonify({"error": "Faltan campos: 'name' y 'email'"}), 400
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('INSERT INTO users (name, email) VALUES (%s, %s) RETURNING id;', (data['name'], data['email']))
            user_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            return jsonify({"id": user_id, "message": "Usuario creado"}), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if request.method == 'DELETE':
        if not data.get('id'):
            return jsonify({"error": "Falta 'id' para eliminar"}), 400
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('DELETE FROM users WHERE id = %s;', (data['id'],))
            conn.commit()
            cur.close()
            conn.close()
            return jsonify({"message": "Usuario eliminado correctamente"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT id, name, email FROM users ORDER BY id ASC;')
        users = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([{"id": u[0], "name": u[1], "email": u[2]} for u in users]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5002, debug=True)