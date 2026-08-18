from flask import Flask, request, jsonify
from pyrogram import Client
import asyncio
import os

app = Flask(__name__)

# Tumhare pyrogram API credentials
API_ID = 37726903
API_HASH = "46fd42c6c2582ec465f37f1236f975cb"

async def fetch_telegram_code(session_string):
    # in_memory=True is zaroori hai Vercel par taaki files create na ho
    client = Client("temp_session", api_id=API_ID, api_hash=API_HASH, session_string=session_string, in_memory=True)
    
    await client.connect()
    
    otp_message = None
    # Telegram ke official chat (777000) se last 3 messages check karenge
    async for msg in client.get_chat_history(777000, limit=3):
        if "code" in msg.text.lower() or "login code" in msg.text.lower():
            otp_message = msg.text
            break
            
    await client.disconnect()
    return otp_message

@app.route('/api/get_otp', methods=['GET'])
def get_otp():
    session_string = request.args.get('session')
    
    if not session_string:
        return jsonify({"error": "Session string is required"}), 400
        
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    try:
        # Run the async pyrogram task in synchronous Flask route
        code = loop.run_until_complete(fetch_telegram_code(session_string))
        if code:
            return jsonify({"success": True, "code": code})
        else:
            return jsonify({"success": False, "error": "No recent OTP found in the app."})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
