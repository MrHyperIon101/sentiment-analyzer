from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
import os
from dotenv import load_dotenv
from datetime import datetime
import uuid
import torch

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# MongoDB setup
client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
db = client[os.getenv('DATABASE_NAME', 'sentiment_analyzer')]
collection = db.sentiment_analyses

# Initialize sentiment analysis pipeline
print("Loading sentiment analysis model...")
model_name = "cardiffnlp/twitter-roberta-base-sentiment-latest"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSequenceClassification.from_pretrained(model_name)
sentiment_pipeline = pipeline("sentiment-analysis", model=model, tokenizer=tokenizer)
print("Model loaded successfully!")

def preprocess_text(text):
    """Preprocess text for sentiment analysis"""
    # Remove URLs
    import re
    text = re.sub(r'http\S+', '', text)
    # Remove mentions and hashtags symbols (keep the text)
    text = re.sub(r'[@#]', '', text)
    return text.strip()

def analyze_sentiment(text):
    """Analyze sentiment of a single text"""
    processed_text = preprocess_text(text)
    result = sentiment_pipeline(processed_text)[0]
    
    # Map labels to more readable format
    label_mapping = {
        'LABEL_0': 'negative',
        'LABEL_1': 'neutral', 
        'LABEL_2': 'positive',
        'NEGATIVE': 'negative',
        'NEUTRAL': 'neutral',
        'POSITIVE': 'positive'
    }
    
    label = label_mapping.get(result['label'], result['label'].lower())
    confidence = round(result['score'], 4)
    
    return {
        'sentiment': label,
        'confidence': confidence,
        'text': text,
        'processed_text': processed_text
    }

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'message': 'AI Sentiment Analyzer API',
        'status': 'running',
        'endpoints': {
            'analyze_single': '/api/analyze',
            'analyze_batch': '/api/analyze/batch',
            'get_analyses': '/api/analyses',
            'get_stats': '/api/stats'
        }
    })

@app.route('/api/analyze', methods=['POST'])
def analyze_single():
    """Analyze sentiment of a single text"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        
        if not text:
            return jsonify({'error': 'Text is required'}), 400
        
        # Perform sentiment analysis
        result = analyze_sentiment(text)
        
        # Store in MongoDB
        analysis_doc = {
            'id': str(uuid.uuid4()),
            'text': text,
            'sentiment': result['sentiment'],
            'confidence': result['confidence'],
            'processed_text': result['processed_text'],
            'timestamp': datetime.utcnow(),
            'type': 'single'
        }
        
        collection.insert_one(analysis_doc)
        
        return jsonify({
            'success': True,
            'data': {
                'id': analysis_doc['id'],
                'sentiment': result['sentiment'],
                'confidence': result['confidence'],
                'text': text
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze/batch', methods=['POST'])
def analyze_batch():
    """Analyze sentiment of multiple texts"""
    try:
        data = request.get_json()
        texts = data.get('texts', [])
        batch_name = data.get('batch_name', f'Batch_{datetime.now().strftime("%Y%m%d_%H%M%S")}')
        
        if not texts or not isinstance(texts, list):
            return jsonify({'error': 'Texts array is required'}), 400
        
        results = []
        batch_id = str(uuid.uuid4())
        
        for text in texts:
            if isinstance(text, str) and text.strip():
                result = analyze_sentiment(text)
                
                analysis_doc = {
                    'id': str(uuid.uuid4()),
                    'batch_id': batch_id,
                    'batch_name': batch_name,
                    'text': text,
                    'sentiment': result['sentiment'],
                    'confidence': result['confidence'],
                    'processed_text': result['processed_text'],
                    'timestamp': datetime.utcnow(),
                    'type': 'batch'
                }
                
                collection.insert_one(analysis_doc)
                results.append({
                    'id': analysis_doc['id'],
                    'text': text,
                    'sentiment': result['sentiment'],
                    'confidence': result['confidence']
                })
        
        return jsonify({
            'success': True,
            'data': {
                'batch_id': batch_id,
                'batch_name': batch_name,
                'total_analyzed': len(results),
                'results': results
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyses', methods=['GET'])
def get_analyses():
    """Get all sentiment analyses with pagination"""
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        analysis_type = request.args.get('type', 'all')
        
        skip = (page - 1) * limit
        
        # Build query
        query = {}
        if analysis_type != 'all':
            query['type'] = analysis_type
        
        # Get analyses
        analyses = list(collection.find(query)
                       .sort('timestamp', -1)
                       .skip(skip)
                       .limit(limit))
        
        # Convert ObjectId to string and format timestamp
        for analysis in analyses:
            analysis['_id'] = str(analysis['_id'])
            analysis['timestamp'] = analysis['timestamp'].isoformat()
        
        # Get total count
        total = collection.count_documents(query)
        
        return jsonify({
            'success': True,
            'data': {
                'analyses': analyses,
                'pagination': {
                    'page': page,
                    'limit': limit,
                    'total': total,
                    'pages': (total + limit - 1) // limit
                }
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get sentiment analysis statistics"""
    try:
        # Aggregate sentiment counts
        pipeline = [
            {'$group': {
                '_id': '$sentiment',
                'count': {'$sum': 1},
                'avg_confidence': {'$avg': '$confidence'}
            }}
        ]
        
        sentiment_stats = list(collection.aggregate(pipeline))
        
        # Get total analyses
        total_analyses = collection.count_documents({})
        
        # Get recent activity (last 7 days)
        from datetime import timedelta
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_count = collection.count_documents({
            'timestamp': {'$gte': week_ago}
        })
        
        # Format stats
        stats = {
            'total_analyses': total_analyses,
            'recent_analyses': recent_count,
            'sentiment_distribution': {
                'positive': 0,
                'negative': 0,
                'neutral': 0
            },
            'average_confidence': {
                'positive': 0,
                'negative': 0,
                'neutral': 0
            }
        }
        
        for stat in sentiment_stats:
            sentiment = stat['_id']
            if sentiment in stats['sentiment_distribution']:
                stats['sentiment_distribution'][sentiment] = stat['count']
                stats['average_confidence'][sentiment] = round(stat['avg_confidence'], 4)
        
        return jsonify({
            'success': True,
            'data': stats
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Test MongoDB connection
        client.admin.command('ping')
        return jsonify({
            'status': 'healthy',
            'database': 'connected',
            'model': 'loaded'
        })
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
