from flask import Flask, render_template, request, jsonify, send_file, session
import os
import pandas as pd
import json
from datetime import datetime
from dotenv import load_dotenv
from werkzeug.utils import secure_filename
import uuid
from agents.controller import AgentController

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')

# Configuration
UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
PROCESSED_DATA_FOLDER = os.getenv('PROCESSED_DATA_FOLDER', 'processed_data')
MODEL_FOLDER = os.getenv('MODEL_FOLDER', 'models')
ALLOWED_EXTENSIONS = set(os.getenv('ALLOWED_EXTENSIONS', 'csv,xlsx,xls').split(','))
MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', 50)) * 1024 * 1024  # Convert MB to bytes

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['PROCESSED_DATA_FOLDER'] = PROCESSED_DATA_FOLDER
app.config['MODEL_FOLDER'] = MODEL_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Create necessary folders
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_DATA_FOLDER, exist_ok=True)
os.makedirs(MODEL_FOLDER, exist_ok=True)

# Initialize Agent Controller
agent_controller = AgentController(UPLOAD_FOLDER, PROCESSED_DATA_FOLDER, MODEL_FOLDER)

# File tracking (persisted to JSON)
FILE_REGISTRY_PATH = os.path.join(UPLOAD_FOLDER, 'file_registry.json')

def load_file_registry():
    """Load file registry from disk"""
    if os.path.exists(FILE_REGISTRY_PATH):
        with open(FILE_REGISTRY_PATH, 'r') as f:
            return json.load(f)
    return {}

def save_file_registry(registry):
    """Save file registry to disk"""
    with open(FILE_REGISTRY_PATH, 'w') as f:
        json.dump(registry, f, indent=2)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    """Main page with chatbot interface"""
    return render_template('index.html')

@app.route('/api/files', methods=['GET'])
def get_files():
    """Get list of uploaded files"""
    registry = load_file_registry()
    return jsonify({'files': list(registry.values())})

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file and allowed_file(file.filename):
        # Generate unique ID for the file
        file_id = str(uuid.uuid4())
        original_filename = secure_filename(file.filename)
        file_extension = original_filename.rsplit('.', 1)[1].lower()
        stored_filename = f"{file_id}.{file_extension}"
        
        # Save file
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], stored_filename)
        file.save(file_path)
        
        # Update registry
        registry = load_file_registry()
        file_info = {
            'id': file_id,
            'original_name': original_filename,
            'stored_name': stored_filename,
            'upload_date': datetime.now().isoformat(),
            'size': os.path.getsize(file_path),
            'status': 'uploaded'
        }
        registry[file_id] = file_info
        save_file_registry(registry)
        
        return jsonify({'success': True, 'file': file_info})
    
    return jsonify({'error': 'File type not allowed'}), 400

@app.route('/api/delete/<file_id>', methods=['DELETE'])
def delete_file(file_id):
    """Delete uploaded file"""
    registry = load_file_registry()
    
    if file_id not in registry:
        return jsonify({'error': 'File not found'}), 404
    
    file_info = registry[file_id]
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file_info['stored_name'])
    
    # Delete file if exists
    if os.path.exists(file_path):
        os.remove(file_path)
    
    # Remove from registry
    del registry[file_id]
    save_file_registry(registry)
    
    return jsonify({'success': True})

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages with AI agent"""
    data = request.json
    message = data.get('message', '')
    file_id = data.get('file_id', None)
    
    try:
        # Use AI orchestrator to respond
        response_text = agent_controller.chat(message, file_id)
        
        return jsonify({
            'success': True,
            'response': response_text,
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'response': f'Error: {str(e)}',
            'timestamp': datetime.now().isoformat()
        })

@app.route('/api/process/<file_id>', methods=['POST'])
def process_file(file_id):
    """Process uploaded file - Step 1"""
    registry = load_file_registry()
    
    if file_id not in registry:
        return jsonify({'error': 'File not found'}), 404
    
    file_info = registry[file_id]
    result = agent_controller.process_uploaded_file(file_id, file_info['stored_name'])
    
    # Update registry with processing status
    if result['success']:
        registry[file_id]['status'] = 'processed'
        save_file_registry(registry)
    
    return jsonify(result)

@app.route('/api/analyze/<file_id>', methods=['POST'])
def analyze_file(file_id):
    """Run AI analysis on processed file - Step 2"""
    result = agent_controller.analyze_data_with_ai(file_id)
    return jsonify(result)

@app.route('/api/train/<file_id>', methods=['POST'])
def train_models(file_id):
    """Train ML models - Step 3"""
    data = request.json
    target_column = data.get('target_column')
    
    if not target_column:
        return jsonify({'error': 'target_column is required'}), 400
    
    result = agent_controller.train_ml_models(file_id, target_column)
    return jsonify(result)

@app.route('/api/evaluate/<file_id>', methods=['POST'])
def evaluate_model(file_id):
    """Evaluate and improve model - Step 4"""
    result = agent_controller.evaluate_and_improve(file_id)
    return jsonify(result)

@app.route('/api/save-model/<file_id>', methods=['POST'])
def save_model(file_id):
    """Save final model - Step 5"""
    result = agent_controller.save_final_model(file_id)
    return jsonify(result)

@app.route('/api/pipeline/<file_id>', methods=['POST'])
def run_pipeline(file_id):
    """Run complete pipeline automatically"""
    data = request.json
    target_column = data.get('target_column')
    
    if not target_column:
        return jsonify({'error': 'target_column is required'}), 400
    
    registry = load_file_registry()
    if file_id not in registry:
        return jsonify({'error': 'File not found'}), 404
    
    file_info = registry[file_id]
    result = agent_controller.run_complete_pipeline(
        file_id, file_info['stored_name'], target_column
    )
    
    # Update registry
    registry[file_id]['status'] = 'completed'
    save_file_registry(registry)
    
    return jsonify(result)

@app.route('/api/download-model/<file_id>', methods=['GET'])
def download_model(file_id):
    """Download trained model"""
    workflow_state = agent_controller.workflow_state.get(file_id, {})
    model_path = workflow_state.get('model_path')
    
    if not model_path or not os.path.exists(model_path):
        return jsonify({'error': 'Model not found'}), 404
    
    return send_file(
        model_path,
        as_attachment=True,
        download_name=os.path.basename(model_path)
    )

@app.route('/api/status/<file_id>', methods=['GET'])
def get_status(file_id):
    """Get workflow status for a file"""
    status = agent_controller.get_workflow_status(file_id)
    return jsonify(status)

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'forecast_chatbot',
        'files_uploaded': len(load_file_registry())
    })

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
