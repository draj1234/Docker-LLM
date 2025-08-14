# Save this file as app.py
from flask import Flask, request, jsonify, send_from_directory
import requests
import json
import os
import logging

app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variable to store available models
available_models = []

def load_models():
    """Load available models from models.json configuration file."""
    global available_models
    models_file = os.path.join(os.path.dirname(__file__), 'models.json')
    try:
        with open(models_file, 'r') as f:
            available_models = json.load(f)
        logger.info(f"Loaded {len(available_models)} models from configuration")
        return True
    except FileNotFoundError:
        logger.error(f"models.json file not found at {models_file}")
        return False
    except json.JSONDecodeError as e:
        logger.error(f"Error parsing models.json: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error loading models: {e}")
        return False

def get_model_by_name(model_name):
    """Get model configuration by name."""
    for model in available_models:
        if model['name'] == model_name:
            return model
    return None

def get_default_model():
    """Get the default model from configuration."""
    for model in available_models:
        if model.get('default', False):
            return model
    # Return first model if no default is specified
    return available_models[0] if available_models else None

# Load models at startup
if not load_models():
    # Fallback to hardcoded model if config file is missing
    available_models = [
        {
            "name": "ai/qwen3",
            "display_name": "Qwen3",
            "default": True
        }
    ]
    logger.warning("Using fallback model configuration")

# Route to return available models
@app.route('/api/models')
def get_models():
    """Return list of available models."""
    return jsonify({
        "models": available_models,
        "current_model": request.args.get('current', get_default_model()['name'] if get_default_model() else None)
    })

# Route to serve the main HTML file
@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

# Route to act as a proxy for the Docker Model Runner
@app.route('/api/chat', methods=['POST'])
def proxy_chat():
    data = request.get_json()
    prompt = data.get('prompt')
    model_name = data.get('model')  # Get model from request, if provided
    
    if not prompt:
        return jsonify({"error": "Prompt is missing"}), 400
    
    # Determine which model to use
    selected_model = None
    if model_name:
        selected_model = get_model_by_name(model_name)
        if not selected_model:
            return jsonify({"error": f"Model '{model_name}' not found"}), 400
    
    # Use selected model or fall back to default
    if not selected_model:
        selected_model = get_default_model()
        if not selected_model:
            return jsonify({"error": "No models available"}), 500
    
    logger.info(f"Using model: {selected_model['name']}")

    if not prompt:
        return jsonify({"error": "Prompt is missing"}), 400

    # --- THIS IS THE CORRECTED URL ---
    # The Docker Model Runner API requires specifying the engine in the path.
    docker_api_url = 'http://localhost:12434/engines/llama.cpp/v1/chat/completions'
    
    payload = {
        #"model": "ai/deepseek-r1-distill-llama",
        #"model": "ai/smollm3",
        "model": "ai/qwen3",
        "messages": [
            {
                "role": "user",
                "content": prompt
            }
        ]
    }

    try:
        print(f"\nSending POST request to the correct URL: {docker_api_url}")
        response = requests.post(docker_api_url, json=payload)
        response.raise_for_status()  # This will raise an error for 4xx or 5xx responses
        
        print("Successfully received response from model!")
        return jsonify(response.json())

    except requests.exceptions.RequestException as e:
        print(f"Error connecting to Docker Model Runner: {e}")
        # Try to get more details from the response if available
        error_details = "No additional details."
        if e.response is not None:
            try:
                error_details = e.response.json()
            except json.JSONDecodeError:
                error_details = e.response.text
        
        return jsonify({
            "error": "Could not connect to the model runner API.", 
            "details": str(e),
            "response_from_server": error_details
        }), 502

# Route to return application version
@app.route('/api/version')
def get_version():
    version_file = os.path.join(os.path.dirname(__file__), 'VERSION')
    try:
        with open(version_file, 'r') as f:
            version = f.read().strip()
        return jsonify({
            "version": version,
            "service": "Docker-LLM"
        })
    except FileNotFoundError:
        return jsonify({"error": "Version file not found"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Main entry point to run the app
if __name__ == '__main__':
    print("Starting Flask server with corrected API URL...")
    print("Open your browser and go to http://127.0.0.1:5000")
    app.run(port=5000, debug=True)
