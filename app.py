"""
RE Follow-Up Generator — Flask API + Web UI
Takes lead details → outputs personalized email/DM/SMS sequences
"""

import os
import json
from flask import Flask, request, jsonify, render_template, Response
from datetime import datetime

app = Flask(__name__, template_folder='templates')

# Import sequence generators
from utils.sequences import (
    generate_email_sequence,
    generate_dm_sequence,
    generate_sms_sequence,
    generate_icebreaker
)

# Lead categories for context
PROPERTY_TYPES = [
    "Single Family Home",
    "Condo/Townhouse", 
    "Multi-Family",
    "Commercial",
    "Land",
    "Luxury",
    "Investment Property"
]

TIMELINES = [
    "Ready now",
    "Within 30 days",
    "Within 60 days",
    "Within 90 days",
    "Just browsing"
]

BUDGET_RANGES = [
    "Under $100K",
    "$100K - $250K",
    "$250K - $500K",
    "$500K - $1M",
    "$1M+"
]


@app.route('/')
def index():
    """Serve the web UI"""
    return render_template('index.html')


@app.route('/api/generate', methods=['POST'])
def generate_sequences():
    """
    Generate personalized sequences from lead details
    Expected JSON payload:
    {
        "lead_name": str,
        "property_type": str,
        "budget": str,
        "timeline": str,
        "source": str (optional, e.g., "Instagram", "Zillow", "Realtor.com"),
        "notes": str (optional)
    }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['lead_name', 'property_type', 'budget', 'timeline']
        for field in required:
            if not data.get(field):
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Generate sequences
        lead_context = {
            'name': data['lead_name'],
            'property_type': data['property_type'],
            'budget': data['budget'],
            'timeline': data['timeline'],
            'source': data.get('source', 'Unknown'),
            'notes': data.get('notes', '')
        }
        
        use_ai = data.get('ai_enhance', False)
        
        sequences = {
            'email': generate_email_sequence(lead_context),
            'dm': generate_dm_sequence(lead_context),
            'sms': generate_sms_sequence(lead_context),
            'icebreaker': generate_icebreaker(lead_context)
        }
        
        # Apply AI enhancement if requested and API key available
        ai_enhanced = {}
        if use_ai:
            from utils.sequences import enhance_with_ai
            for seq_type, seq_data in sequences.items():
                if seq_type == 'icebreaker':
                    ai_enhanced[seq_type] = enhance_with_ai(lead_context, seq_type, seq_data)
                else:
                    ai_enhanced[seq_type] = {}
                    for day, text in seq_data.items():
                        ai_enhanced[seq_type][day] = enhance_with_ai(lead_context, f"{seq_type}_{day}", text)
        
        response_data = {
            'success': True,
            'lead': lead_context,
            'sequences': sequences,
            'generated_at': datetime.utcnow().isoformat()
        }
        
        if ai_enhanced:
            response_data['ai_enhanced'] = ai_enhanced
        
        return jsonify(response_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'RE Follow-Up Generator',
        'version': '1.0.0'
    })


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)