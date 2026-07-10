import os
import uuid
import json
import requests
from flask import Flask, request, jsonify, render_template, Response, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from huggingface_hub import login

load_dotenv()  # Load environment variables from .env file
HF_TOKEN = os.environ.get('HF_TOKEN', None)
if not HF_TOKEN:
    print("Warning: HF_TOKEN is not set in the environment variables. Some features may not work.")
else:
    login(HF_TOKEN)  # Log in to Hugging Face Hub if token is provided
    
app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Dictionary to cache loaded Whisper models
# To prevent reloading the model on every request
LOADED_MODELS = {}

# Allowed audio extensions
ALLOWED_EXTENSIONS = {'m4a', 'mp3', 'wav', 'ogg', 'flac', 'aac', 'webm'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_whisper_model(model_size):
    """Retrieve cached model or load it if not cached."""
    global LOADED_MODELS
    if model_size not in LOADED_MODELS:
        from faster_whisper import WhisperModel
        # Device: CPU for local compatibility, compute_type: float32 for CPU
        print(f"Loading Whisper model '{model_size}'...")
        # device="cpu", compute_type="float32" is the standard setup for mac CPU execution
        model = WhisperModel(model_size, device="cpu", compute_type="float32")
        LOADED_MODELS[model_size] = model
        print(f"Model '{model_size}' loaded successfully.")
    return LOADED_MODELS[model_size]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/models', methods=['GET'])
def get_models():
    """List available models and whether they are currently loaded in RAM."""
    models_info = [
        {
            "id": "tiny",
            "name": "Tiny",
            "desc": "Fastest, lowest RAM usage, basic accuracy",
            "loaded": "tiny" in LOADED_MODELS
        },
        {
            "id": "base",
            "name": "Base",
            "desc": "Recommended default. Good balance of speed and accuracy",
            "loaded": "base" in LOADED_MODELS
        },
        {
            "id": "small",
            "name": "Small",
            "desc": "High accuracy, slower speed",
            "loaded": "small" in LOADED_MODELS
        },
        {
            "id": "medium",
            "name": "Medium",
            "desc": "Excellent accuracy, slow speed, high RAM usage",
            "loaded": "medium" in LOADED_MODELS
        },
        {
            "id": "large-v3-turbo",
            "name": "Large Turbo",
            "desc": "Highest speed-to-accuracy ratio.",
            "loaded": "large-v3-turbo" in LOADED_MODELS
        }
    ]

    return jsonify(models_info)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"error": "No file part in the request"}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No file selected"}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Generate a unique filename using UUID to prevent conflicts
        file_ext = filename.rsplit('.', 1)[1].lower()
        file_id = str(uuid.uuid4())
        unique_filename = f"{file_id}.{file_ext}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        
        file.save(file_path)
        return jsonify({
            "file_id": file_id,
            "filename": filename,
            "saved_name": unique_filename
        })
    
    return jsonify({"error": "Unsupported file format"}), 400

@app.route('/api/transcribe/<file_id>', methods=['GET'])
def transcribe_stream(file_id):
    model_size = request.args.get('model', 'base')
    if model_size not in ['tiny', 'base', 'small', 'medium', 'large-v3-turbo']:
        return jsonify({"error": "Invalid model size specified"}), 400
    
    # Locate the uploaded file
    file_path = None
    for ext in ALLOWED_EXTENSIONS:
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}.{ext}")
        if os.path.exists(temp_path):
            file_path = temp_path
            break
            
    if not file_path:
        return jsonify({"error": "File not found"}), 404
        
    def generate():
        try:
            model = get_whisper_model(model_size)
            
            # Run transcription
            # vad_filter=True removes silence blocks and improves quality
            segments, info = model.transcribe(file_path, beam_size=5, vad_filter=True)
            
            duration = info.duration
            yield f"data: {json.dumps({'event': 'start', 'duration': duration, 'language': info.language})}\n\n"
            
            for segment in segments:
                segment_data = {
                    "event": "segment",
                    "start": round(segment.start, 2),
                    "end": round(segment.end, 2),
                    "text": segment.text.strip()
                }
                yield f"data: {json.dumps(segment_data)}\n\n"
                
                # Report progress based on timestamp reached
                if duration > 0:
                    progress = min(100.0, (segment.end / duration) * 100.0)
                    yield f"data: {json.dumps({'event': 'progress', 'progress': round(progress, 1)})}\n\n"
            
            yield f"data: {json.dumps({'event': 'completed'})}\n\n"
            
        except GeneratorExit:
            # Standard cleanup if client drops connection
            print(f"Client disconnected during transcription of {file_id}")
        except Exception as e:
            print(f"Error during transcription: {str(e)}")
            yield f"data: {json.dumps({'event': 'error', 'message': str(e)})}\n\n"
        finally:
            # Always delete the file after transcription
            if file_path and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                    print(f"Successfully deleted temporary file: {file_path}")
                except Exception as ex:
                    print(f"Failed to delete file {file_path}: {str(ex)}")

    return Response(generate(), mimetype='text/event-stream')

@app.route('/api/ollama-models', methods=['GET'])
def get_ollama_models():
    """Fetch available models from the local Ollama instance if running."""
    try:
        response = requests.get('http://127.0.0.1:11434/api/tags', timeout=2)
        if response.status_code == 200:
            models_data = response.json()
            models = [m['name'] for m in models_data.get('models', [])]
            return jsonify(models)
    except Exception:
        pass
    return jsonify([])

@app.route('/api/generate-notes', methods=['POST'])
def generate_notes():
    """Stream AI study notes from Ollama or OpenAI based on the transcript."""
    data = request.json or {}
    text = data.get('text', '')
    provider = data.get('provider', 'ollama')
    model = data.get('model', '')
    api_key = data.get('api_key', '')
    template = data.get('template', 'guide')

    if not text:
        return jsonify({"error": "No transcript text provided"}), 400

    # Prompts for college-level study notes
    templates = {
        "cornell": (
            "Cornell Notes format. You must format the notes in clear markdown sections:\n"
            "1. # Topic & Key Information\n"
            "2. # Cues & Questions (Create a list of key definitions, core terms, and flashcard questions)\n"
            "3. # Detailed Lecture Notes (Elaborate in extreme depth on all concepts, ideas, details, formulas, and examples from the transcript. Do not summarize briefly!)\n"
            "4. # Summary (A cohesive 3-5 sentence synthesis of the entire lecture at the bottom)."
        ),
        "guide": (
            "Comprehensive Study Guide. Break down the lecture into logical learning modules. For each module, provide:\n"
            "- Core concepts explained in deep, rigorous academic detail.\n"
            "- Key vocabulary terms defined in bold.\n"
            "- Concrete examples, case studies, or analogies.\n"
            "- Equations, mathematical formulas, or pseudo-code if applicable.\n"
            "Make this guide extremely detailed for thorough college study."
        ),
        "outline": (
            "Hierarchical Outlining style. Provide traditional structured notes using a nested outline hierarchy:\n"
            "I. Main Topic\n"
            "   A. Sub-topic\n"
            "      1. Supporting detail / Explanation\n"
            "      2. Example or term definition\n"
            "Ensure that every single sub-point mentioned in the lecture transcript is fully covered and explained in detail."
        ),
        "qa": (
            "Q&A Study Guide & Flashcards. Generate a list of at least 8 challenging, conceptual study questions based on the lecture material. For each question, provide:\n"
            "- A highly detailed, explanatory answer.\n"
            "- Core definitions, underlying theory, and step-by-step reasoning.\n"
            "- Application examples to ensure absolute mastery of the concepts."
        )
    }

    selected_instruction = templates.get(template, templates["guide"])

    prompt = (
        f"You are an elite academic assistant. Your task is to generate extremely detailed, structured, "
        f"and comprehensive college-level study notes from the provided lecture transcript.\n\n"
        f"Target Style:\n{selected_instruction}\n\n"
        f"Guidelines:\n"
        f"1. Provide deep, comprehensive notes. Elaborate fully on all definitions, theories, explanations, and examples.\n"
        f"2. Use clean markdown formatting (headers, bold text, bullet points, blockquotes).\n"
        f"3. Maintain a professional, clear, and academic tone.\n"
        f"4. Do NOT give a brief summary; give complete, exhaustive notes suitable for studying for a college final exam.\n\n"
        f"Lecture Transcript:\n---\n{text}\n---\n\n"
        f"Generate the detailed notes now:"
    )

    def generate():
        try:
            if provider == 'ollama':
                # Stream from local Ollama
                url = 'http://127.0.0.1:11434/api/generate'
                payload = {
                    "model": model or "llama3.2:3b",
                    "prompt": prompt,
                    "stream": True
                }
                response = requests.post(url, json=payload, stream=True)
                for line in response.iter_lines():
                    if line:
                        chunk = json.loads(line.decode('utf-8'))
                        content = chunk.get('response', '')
                        yield f"data: {json.dumps({'content': content})}\n\n"
            
            elif provider == 'openai':
                # Stream from OpenAI Chat completions
                if not api_key:
                    yield f"data: {json.dumps({'error': 'Missing OpenAI API Key'})}\n\n"
                    return
                url = 'https://api.openai.com/v1/chat/completions'
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
                payload = {
                    "model": model or "gpt-4o-mini",
                    "messages": [{"role": "user", "content": prompt}],
                    "stream": True
                }
                response = requests.post(url, headers=headers, json=payload, stream=True)
                if response.status_code != 200:
                    error_msg = response.text
                    try:
                        error_json = response.json()
                        error_msg = error_json.get('error', {}).get('message', error_msg)
                    except Exception:
                        pass
                    yield f"data: {json.dumps({'error': f'OpenAI Error: {error_msg}'})}\n\n"
                    return
                    
                for line in response.iter_lines():
                    if line:
                        decoded_line = line.decode('utf-8').strip()
                        if decoded_line.startswith("data: "):
                            if decoded_line == "data: [DONE]":
                                break
                            try:
                                chunk = json.loads(decoded_line[6:])
                                content = chunk['choices'][0]['delta'].get('content', '')
                                if content:
                                    yield f"data: {json.dumps({'content': content})}\n\n"
                            except Exception:
                                pass
            else:
                yield f"data: {json.dumps({'error': f'Unknown provider: {provider}'})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"

    return Response(generate(), mimetype='text/event-stream')

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
