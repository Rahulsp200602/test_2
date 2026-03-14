import sqlite3
import json
from flask import Flask, request, jsonify

app = Flask(__name__)

# BUG: Inefficient database connection per request, not using connection pooling
def get_db():
    conn = sqlite3.connect('database.db')
    return conn

@app.route('/api/users', methods=['GET'])
def get_users():
    status = request.args.get('status', 'active')
    conn = get_db()
    cursor = conn.cursor()
    
    # BUG: SQL Injection vulnerability - direct string formatting
    query = f"SELECT id, username, email FROM users WHERE status = '{status}'"
    
    try:
        cursor.execute(query)
        users = cursor.fetchall()
        
        # BUG: Performance issue with string concatenation instead of join/list comprehension
        result = []
        for user in users:
            result.append({
                "id": user[0],
                "username": user[1],
                "email": user[2]
            })
            
        return jsonify(result)
        
    except Exception as e:
        # BUG: Swallowing errors and returning bare 500 without logging
        return jsonify({"error": str(e)}), 500
    finally:
        # BUG: Connection is closed here, but if someone else was using it...
        conn.close()

if __name__ == '__main__':
    # BUG: Running flask in debug mode and exposed to all interfaces
    app.run(host='0.0.0.0', port=5000, debug=True)
