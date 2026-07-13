from flask import Flask, request, jsonify
from dotenv import load_dotenv
import os
import psycopg as psycopg2

load_dotenv()
app = Flask(__name__)
app.url_map.strict_slashes = False


def get_db_connection():
    return psycopg2.connect(
        host=os.environ.get('DB_HOST', 'db'),
        dbname=os.environ.get('POSTGRES_DB', 'library_db'),
        user=os.environ.get('POSTGRES_USER', 'myuser'),
        password=os.environ.get('POSTGRES_PASSWORD', 'mypassword')
    )


@app.route('/')
def home_page():
    return jsonify({"service": "books", "endpoints": ["/books"]})


@app.route('/books', methods=['GET', 'POST', 'PUT', 'DELETE'])
@app.route('/books/', methods=['GET', 'POST', 'PUT', 'DELETE'])
def main_books_crud():
    data = request.get_json(silent=True) or {}

    if request.method == 'PUT':
        if not data.get('id') or 'title' not in data or 'author' not in data:
            return jsonify({"error": "Para actualizar faltan: 'id', 'title' y 'author'"}), 400
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('UPDATE books SET title = %s, author = %s WHERE id = %s;',
                        (data['title'], data['author'], data['id']))
            conn.commit()
            cur.close()
            conn.close()
            return jsonify({"message": f"Libro con ID {data['id']} actualizado con éxito"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if request.method == 'POST':
        if 'title' not in data or 'author' not in data:
            return jsonify({"error": "Faltan campos obligatorios para creación: 'title' y 'author'"}), 400
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('INSERT INTO books (title, author) VALUES (%s, %s) RETURNING id;',
                        (data['title'], data['author']))
            book_id = cur.fetchone()[0]
            conn.commit()
            cur.close()
            conn.close()
            return jsonify({"id": book_id, "message": "Libro añadido con éxito"}), 201
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    if request.method == 'DELETE':
        if not data.get('id'):
            return jsonify({"error": "Para eliminar se requiere el 'id'"}), 400
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute('DELETE FROM books WHERE id = %s;', (data['id'],))
            conn.commit()
            filas_afectadas = cur.rowcount
            cur.close()
            conn.close()
            if filas_afectadas == 0:
                return jsonify({"error": f"No se encontró ningún libro con el ID {data['id']}"}), 404
            return jsonify({"message": f"Libro con ID {data['id']} eliminado correctamente"}), 200
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT id, title, author FROM books ORDER BY id ASC;')
        books = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify([{"id": b[0], "title": b[1], "author": b[2]} for b in books]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=True)