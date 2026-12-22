from flask import Flask, request, jsonify
import torch
import pickle
from torchvision import transforms
from PIL import Image
from src.model import get_model
from src.utils.output_utils import prepare_output
from src.args import get_parser
import os
import requests
from flask_cors import CORS

app = Flask(__name__)
cors_origins = [
    origin.strip()
    for origin in os.environ.get('CORS_ALLOWED_ORIGINS', '').split(',')
    if origin.strip()
]
CORS(app, origins=cors_origins)
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024

MODEL_URL = "https://dl.fbaipublicfiles.com/inversecooking/modelbest.ckpt"
MODEL_PATH = "data/modelbest.ckpt"
GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"

def download_model():
    if not os.path.exists(MODEL_PATH):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        response = requests.get(MODEL_URL, timeout=120)
        response.raise_for_status()
        with open(MODEL_PATH, "wb") as f:
            f.write(response.content)
# Initialize model and vocabularies once when the server starts
data_dir = os.path.join('./', 'data')

ingr_vocab = pickle.load(open(os.path.join(data_dir, 'ingr_vocab.pkl'), 'rb'))
instr_vocab = pickle.load(open(os.path.join(data_dir, 'instr_vocab.pkl'), 'rb'))

# Set device configuration
use_gpu = False
device = torch.device('cuda' if torch.cuda.is_available() and use_gpu else 'cpu')
map_loc = None if torch.cuda.is_available() and use_gpu else 'cpu'

# Initialize model
args = get_parser()
args.maxseqlen = 15
args.ingrs_only = False
model = get_model(args, len(ingr_vocab), len(instr_vocab))
download_model()
model_path = os.path.join(data_dir, 'modelbest.ckpt')
model.load_state_dict(torch.load(model_path, map_location=map_loc))
model.to(device)
model.eval()

# Image transformations
transf_list_batch = [
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize((0.485, 0.456, 0.406), (0.229, 0.224, 0.225))
]
transform = transforms.Compose(transf_list_batch)

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    try:
        # Process image
        image = Image.open(file).convert('RGB')
        image_tensor = transform(image).unsqueeze(0).to(device)

        # Model inference
        with torch.no_grad():
            outputs = model.sample(image_tensor, greedy=True, temperature=1.0, beam=-1, true_ingrs=None)

        ingr_ids = outputs['ingr_ids'].cpu().numpy()
        recipe_ids = outputs['recipe_ids'].cpu().numpy()

        # Prepare output
        outs, valid = prepare_output(recipe_ids[0], ingr_ids[0], ingr_vocab, instr_vocab)

        if not valid['is_valid']:
            return jsonify({
                'error': 'Invalid recipe generated',
                'reason': valid['reason']
            }), 400

        response = {
            'title': outs['title'],
            'ingredients': outs['ingrs'],
            'instructions': outs['recipe'],
            'status': 'success'
        }

        return jsonify(response)

    except Exception:
        app.logger.exception('Recipe inference request failed')
        return jsonify({'error': 'The image could not be processed.'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json(silent=True)
    message = data.get('message') if isinstance(data, dict) else None
    if not isinstance(message, str) or not message.strip():
        return jsonify({'error': 'A message is required.'}), 400
    message = message.strip()
    if len(message) > 4000:
        return jsonify({'error': 'Messages must be 4,000 characters or fewer.'}), 400

    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        return jsonify({'error': 'The cooking assistant is not configured on this server.'}), 503

    prompt = (
        'You are a helpful recipe assistant. Answer practical questions about '
        'cooking, recipes, and ingredients. If the question is unrelated to '
        'food or cooking, politely redirect the user. User question: ' + message
    )
    try:
        response = requests.post(
            GEMINI_API_URL,
            params={'key': api_key},
            json={
                'contents': [{'parts': [{'text': prompt}]}],
                'generationConfig': {
                    'temperature': 0.7,
                    'maxOutputTokens': 1024,
                },
            },
            timeout=30,
        )
        response.raise_for_status()
        result = response.json()
        text = result['candidates'][0]['content']['parts'][0]['text']
        if not isinstance(text, str) or not text.strip():
            raise ValueError('The provider returned an empty response.')
        return jsonify({'response': text})
    except (requests.RequestException, KeyError, IndexError, ValueError) as error:
        app.logger.warning(
            'Cooking assistant request failed (%s)', type(error).__name__
        )
        return jsonify({'error': 'The cooking assistant is unavailable right now.'}), 502

if __name__ == '__main__':
    from waitress import serve
    serve(app, host="0.0.0.0", port=8000)
