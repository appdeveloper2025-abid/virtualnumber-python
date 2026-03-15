from flask import Flask, render_template, request, jsonify
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)

# Twilio credentials (set as environment variables)
TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')

if not TWILIO_ACCOUNT_SID or not TWILIO_AUTH_TOKEN:
    print("\n⚠️  ERROR: Twilio credentials not found!")
    print("Please set environment variables:")
    print("  set TWILIO_ACCOUNT_SID=your_account_sid")
    print("  set TWILIO_AUTH_TOKEN=your_auth_token")
    print("\nGet credentials from: https://www.twilio.com/console\n")
    client = None
else:
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

def init_db():
    conn = sqlite3.connect('virtual_numbers.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS user_numbers
                 (id INTEGER PRIMARY KEY, user_id TEXT, phone_number TEXT, created_at TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY, phone_number TEXT, from_number TEXT, 
                  message_body TEXT, received_at TEXT)''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_available_numbers')
def get_available_numbers():
    if not client:
        return jsonify({'success': False, 'error': 'Twilio credentials not configured. Set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN environment variables.'})
    try:
        available = client.available_phone_numbers('US').local.list(limit=10)
        numbers = [{'number': num.phone_number, 'friendly': num.friendly_name} for num in available]
        return jsonify({'success': True, 'numbers': numbers})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/purchase_number', methods=['POST'])
def purchase_number():
    if not client:
        return jsonify({'success': False, 'error': 'Twilio credentials not configured'})
    
    data = request.json
    phone_number = data.get('phone_number')
    user_id = data.get('user_id', 'anonymous')
    
    try:
        # Purchase the number
        incoming = client.incoming_phone_numbers.create(
            phone_number=phone_number,
            sms_url=request.url_root + 'sms_webhook'
        )
        
        # Save to database
        conn = sqlite3.connect('virtual_numbers.db')
        c = conn.cursor()
        c.execute('INSERT INTO user_numbers VALUES (NULL, ?, ?, ?)',
                  (user_id, phone_number, datetime.now().isoformat()))
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'number': phone_number})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@app.route('/sms_webhook', methods=['POST'])
def sms_webhook():
    from_number = request.form.get('From')
    to_number = request.form.get('To')
    body = request.form.get('Body')
    
    # Save message to database
    conn = sqlite3.connect('virtual_numbers.db')
    c = conn.cursor()
    c.execute('INSERT INTO messages VALUES (NULL, ?, ?, ?, ?)',
              (to_number, from_number, body, datetime.now().isoformat()))
    conn.commit()
    conn.close()
    
    resp = MessagingResponse()
    return str(resp)

@app.route('/get_messages/<phone_number>')
def get_messages(phone_number):
    conn = sqlite3.connect('virtual_numbers.db')
    c = conn.cursor()
    c.execute('SELECT from_number, message_body, received_at FROM messages WHERE phone_number = ? ORDER BY received_at DESC',
              (phone_number,))
    messages = [{'from': row[0], 'body': row[1], 'time': row[2]} for row in c.fetchall()]
    conn.close()
    return jsonify({'success': True, 'messages': messages})

if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)
