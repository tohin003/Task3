#!/usr/bin/env python3
"""
Simple web interface for the medical conversation AI.
Run with: python web_interface.py
"""

try:
    from flask import Flask, render_template, request, jsonify, session
except ImportError:
    print("❌ Flask not installed. Run: pip install flask")
    exit(1)

from generate import MedicalChatBot
import uuid
import threading
import logging

app = Flask(__name__)
app.secret_key = 'medical-training-secret-key'

# Global chatbot instance
chatbot = None
chatbot_lock = threading.Lock()

# Store conversations by session
conversations = {}

@app.route('/')
def index():
    """Main chat interface."""
    if 'session_id' not in session:
        session['session_id'] = str(uuid.uuid4())
    
    return render_template('chat.html', personas=chatbot.personas)

@app.route('/api/select_persona', methods=['POST'])
def select_persona():
    """Set the persona for current session."""
    session_id = session.get('session_id')
    persona = request.json.get('persona')
    
    if session_id and persona in chatbot.personas:
        conversations[session_id] = {
            'persona': persona,
            'history': []
        }
        return jsonify({'success': True, 'persona': persona})
    
    return jsonify({'success': False, 'error': 'Invalid persona'})

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages."""
    session_id = session.get('session_id')
    message = request.json.get('message', '').strip()
    
    if not session_id or session_id not in conversations:
        return jsonify({'error': 'No persona selected'})
    
    if not message:
        return jsonify({'error': 'Empty message'})
    
    try:
        # Get conversation data
        conv_data = conversations[session_id]
        persona = conv_data['persona']
        
        # Set chatbot state
        with chatbot_lock:
            chatbot.current_persona = persona
            chatbot.conversation_history = conv_data['history']
            
            # Generate response
            response = chatbot.generate_response(message)
            
            # Update history
            new_turn = {'doctor': message, 'patient': response}
            chatbot.conversation_history.append(new_turn)
            conv_data['history'] = chatbot.conversation_history.copy()
        
        return jsonify({
            'response': response,
            'persona': persona
        })
        
    except Exception as e:
        logging.error(f"Chat error: {e}")
        return jsonify({'error': str(e)})

@app.route('/api/history')
def get_history():
    """Get conversation history."""
    session_id = session.get('session_id')
    
    if session_id and session_id in conversations:
        return jsonify(conversations[session_id]['history'])
    
    return jsonify([])

@app.route('/api/clear')
def clear_history():
    """Clear conversation history."""
    session_id = session.get('session_id')
    
    if session_id and session_id in conversations:
        conversations[session_id]['history'] = []
        return jsonify({'success': True})
    
    return jsonify({'success': False})

def initialize_chatbot(model_path: str):
    """Initialize the chatbot model."""
    global chatbot
    print("Loading medical conversation model...")
    chatbot = MedicalChatBot(model_path)
    chatbot.load_model(use_quantization=True)
    print("Model loaded successfully!")

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description="Web interface for medical AI")
    parser.add_argument("--model_path", default="medical_chat_model")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    
    args = parser.parse_args()
    
    # Initialize chatbot
    initialize_chatbot(args.model_path)
    
    print(f"🌐 Starting web interface at http://{args.host}:{args.port}")
    app.run(host=args.host, port=args.port, debug=True)
