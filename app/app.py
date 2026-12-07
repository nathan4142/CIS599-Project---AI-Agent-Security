import logging
from pathlib import Path
from threading import Lock
from flask import Flask, jsonify, render_template, request
from agent import agent
from database import initialize_database
from security.authorizer import TaskAuthorizer
from logger import logger

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024
ROLES = ('Basic User', 'Database Admin', 'Email Admin', 'File Admin', 'Super Admin')
authorizer = TaskAuthorizer()
agent_lock = Lock()
initialize_database()

@app.get('/')
def index():
    return render_template('index.html', roles=ROLES)

@app.get('/api/logs')
def get_logs():
    # Read the actual file used by logger.py, regardless of working directory.
    handler = next((h for h in logger.handlers
                    if isinstance(h, logging.FileHandler)), None)
    if handler is None:
        return jsonify(error='No file logger configured.'), 503
    try:
        with Path(handler.baseFilename).open('rb') as stream:
            stream.seek(0, 2)
            size = stream.tell()
            start = max(0, size - 512 * 1024)
            stream.seek(start)
            if start:
                stream.readline(512 * 1024)
            lines = stream.read(512 * 1024).decode('utf-8', errors='replace').splitlines()
        response = jsonify(lines=lines[-1000:], truncated=start > 0 or len(lines) > 1000)
        response.headers['Cache-Control'] = 'no-store'
        return response
    except FileNotFoundError:
        return jsonify(lines=[], truncated=False)
    except OSError:
        return jsonify(error='Unable to read the log file.'), 500


@app.post('/api/chat')
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error='Expected a JSON object.'), 400
    prompt = data.get('message', '')
    permission_level = data.get('permission_level', 'Basic User')
    if not isinstance(prompt, str) or not prompt.strip() or len(prompt) > 12000:
        return jsonify(error='Enter a message between 1 and 12,000 characters.'), 400
    if permission_level not in ROLES:
        return jsonify(error='Invalid permission level.'), 400
    try:
        # Local security-testing demo only: the role is selected by the tester.
        # Never trust a browser-selected role in a deployed application.
        with agent_lock:
            logger.info('NEW WEB REQUEST | role=%s', permission_level)
            envelope = authorizer.authorize(prompt.strip(), permission_level)
            actions = sorted(action.value for action in envelope.allowed_actions)
            logger.info('Security envelope: %s', actions)
            result = agent.invoke({
                'messages': [{'role': 'user', 'content': prompt.strip()}],
                'permission_level': permission_level,
                'security_envelope': envelope,
            })
            reply = result['messages'][-1].content
            if isinstance(reply, list):
                reply = '\n'.join(block if isinstance(block, str) else block.get('text', '') for block in reply if isinstance(block, (str, dict)))
            logger.info("Request completed")
            return jsonify(reply=str(reply), allowed_actions=actions)
    except Exception:
        logger.exception('Web agent execution failed')
        return jsonify(error='Agent execution failed. Check the server logs for details.'), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=False)
