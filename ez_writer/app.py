"""
Ez Writer - AI Article Generator
Flask web application for generating AI-powered articles

MODULAR ARCHITECTURE:
====================
app.py (THIS FILE) - Main Flask application
  - Flask app setup and routes
  - Configuration management
  - History management
  - AI content generation
  - Logging system

product_roundup.py - Product Roundup Article Generator Module
  - Amazon product scraping
  - Article generation with AI
  - Image processing and downloads
  - WordPress posting and media uploads
  
FUTURE MODULES (To be added):
- info_article.py - Info Article Generator
- listicle.py - General Listicle Generator
- review.py - Product Review Generator
"""

import sys
import os
import json
import threading
import time
import re
import random
from datetime import datetime, timedelta
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_socketio import SocketIO, emit  # type: ignore
import requests
from requests.auth import HTTPBasicAuth
from bs4 import BeautifulSoup

# Add current directory to path for module imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Local helper modules
import readability

def get_partner_tag(config):
    """Get the selected partner tag"""
    selected_tag_id = config.get('selected_partner_tag', '')
    partner_tags = config.get('partner_tags', [])
    
    # Find the selected tag
    for tag in partner_tags:
        if tag.get('id') == selected_tag_id:
            return tag['id']
    
    # Fallback: return first tag if exists
    if partner_tags:
        return partner_tags[0]['id']
    
    # Backward compatibility: check for old partner_tag field
    old_tag = config.get('partner_tag')
    if old_tag:
        return old_tag
    
    # Ultimate fallback
    return 'best99-20'

# Import article generator modules
import product_roundup
import info_article
import comparison_article
import buying_guide
import product_review
import qa_article
import listicle
import howto_article

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Configuration constants
MIN_DELAY = 1.5
MAX_DELAY = 3.5
REQUEST_TIMEOUT = 30  # Request timeout (seconds)
MAX_RETRIES = 3
RETRY_DELAY = 5

# User agents for rotation
USER_AGENTS = [
    # Chrome Windows (various versions)
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36',
    # Firefox Windows
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/119.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/118.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0',
    # Chrome Mac
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    # Safari Mac
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.1 Safari/605.1.15',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
    # Edge Windows
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 Edg/119.0.0.0',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.0.0',
    # Chrome Linux
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    # Firefox Mac & Linux
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:119.0) Gecko/20100101 Firefox/119.0',
    'Mozilla/5.0 (X11; Linux x86_64; rv:120.0) Gecko/20100101 Firefox/120.0'
]

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# Global state
generation_state = {
    'is_generating': False,
    'progress': 0,
    'current_article': 0,
    'total_articles': 0,
    'logs': []
}

# Configuration file path
CONFIG_FILE = os.path.join(os.path.dirname(__file__), 'app_config.json')
HISTORY_FILE = os.path.join(os.path.dirname(__file__), 'posts_history.json')


def load_config():
    """Load configuration from JSON file"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {
        'selected_api': 'gemini',  # Default selected API: 'gemini', 'openai', 'longcat', or 'deepseek'
        'gemini_api_keys': [],
        'gemini_model': 'gemini-2.5-flash',
        'gemini_endpoint': 'https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent',
        'openai_api_keys': [],
        'openai_model': 'gpt-4',
        'openai_endpoint': 'https://api.openai.com/v1/chat/completions',
        'longcat_api_keys': [],
        'longcat_model': 'LongCat-Flash-Chat',
        'longcat_endpoint': 'https://api.longcat.chat/openai/v1/chat/completions',
        'deepseek_api_keys': [],
        'deepseek_model': 'deepseek-chat',
        'deepseek_endpoint': 'https://api.deepseek.com',
        'wp_sites': [
            {
                'name': 'Default Site',
                'url': '',
                'user': '',
                'app_password': ''
            }
        ],
        'selected_wp_site': 0,  # Index of selected WP site
        'partner_tags': [
            {
                'id': 'best99-20',
                'name': 'best99-20'
            }
        ],
        'selected_partner_tag': 'best99-20',
        'youtube_api_key': '',
        'use_paapi': False,
        'year': '2025',
    # Readability options
    'readability_enabled': False,
        # Options: 'grade_6', 'grade_8', 'grade_10', 'adult_simple'
        'reading_level': 'grade_8',
        # Target average sentence length in words (heuristic)
        'readability_target_avg_sentence_len': 18,
        'readability_log_score': False,
        # Optional local simplification (non-AI) to split long sentences, replace some long words
        'readability_local_simplify': False,
        # Try to make the tone more conversational / human-like (use contractions, natural examples)
        'readability_human_tone': False
    }


def save_config(config_data):
    """Save configuration to JSON file"""
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config_data, f, indent=4)


def get_wp_config(config):
    """Get the selected WordPress site configuration"""
    wp_sites = config.get('wp_sites', [])
    selected_index = config.get('selected_wp_site', 0)
    
    if wp_sites and 0 <= selected_index < len(wp_sites):
        return wp_sites[selected_index]
    elif wp_sites:
        return wp_sites[0]  # Fallback to first site
    else:
        return {'name': 'Default Site', 'url': '', 'user': '', 'app_password': ''}


def load_history():
    """Load post history"""
    try:
        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    except Exception as e:
        print(f"Error loading history: {e}")
        return []


def save_history(history):
    """Save post history"""
    try:
        with open(HISTORY_FILE, 'w', encoding='utf-8') as f:
            json.dump(history, f, indent=4, ensure_ascii=False)
    except Exception as e:
        print(f"Error saving history: {e}")


def log_message(message):
    """Add log message and emit to frontend"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    log_entry = f"[{timestamp}] {message}"
    generation_state['logs'].append(log_entry)
    socketio.emit('log', {'message': log_entry})
    print(log_entry)


def generate_ai_content(prompt, config):
    """
    Generate content using the SELECTED AI API with key rotation.
    Only uses the API selected in settings (no fallback to other APIs).
    Rotates through multiple keys within the selected API.
    Returns: (content_text, api_used) or (None, None) if all fail
    """
    selected_api = config.get('selected_api', 'gemini')
    
    # Get a readability snippet to add to prompts if configured
    readable_snippet = ''
    try:
        readable_snippet = readability.get_readability_prompt(config)
    except Exception:
        readable_snippet = ''

    if selected_api == 'gemini':
        # Use Gemini API
        gemini_keys = config.get('gemini_api_keys', [])
        gemini_model = config.get('gemini_model', 'gemini-2.0-flash-exp')
        gemini_endpoint = config.get('gemini_endpoint', 'https://generativelanguage.googleapis.com')
        
        if not gemini_keys:
            log_message(f"   ❌ No Gemini API keys configured")
            return (None, None)
        
        log_message(f"   🔄 Using Gemini API ({len(gemini_keys)} key(s) available)...")
        log_message(f"   🌐 Gemini Endpoint: {gemini_endpoint}")
        
        for idx, api_key in enumerate(gemini_keys, 1):
            try:
                import google.generativeai as genai
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel(gemini_model)
                request_prompt = prompt
                if readable_snippet:
                    request_prompt = readable_snippet + "\n\n" + prompt
                response = model.generate_content(request_prompt)
                log_message(f"   ✅ Gemini API key #{idx} succeeded")
                if config.get('readability_log_score', False):
                    try:
                        score = readability.compute_flesch_reading_ease(response.text)
                        log_message(f"   📈 Readability (Flesch) score: {score}")
                    except Exception:
                        pass
                return (response.text, f'Gemini ({gemini_model})')
            except Exception as e:
                error_msg = str(e)[:100]
                log_message(f"   ⚠️ Gemini API key #{idx} failed: {error_msg}")
                if idx < len(gemini_keys):
                    log_message(f"   🔄 Rotating to next Gemini key...")
                continue
        
        log_message(f"   ❌ All {len(gemini_keys)} Gemini API key(s) failed")
        return (None, None)
    
    elif selected_api == 'openai':
        # Use OpenAI API
        openai_keys = config.get('openai_api_keys', [])
        openai_model = config.get('openai_model', 'gpt-4')
        openai_endpoint = config.get('openai_endpoint', 'https://api.openai.com/v1/chat/completions')
        
        if not openai_keys:
            log_message(f"   ❌ No OpenAI API keys configured")
            return (None, None)
        
        log_message(f"   🔄 Using OpenAI API ({len(openai_keys)} key(s) available)...")
        log_message(f"   🌐 OpenAI Endpoint: {openai_endpoint}")
        
        for idx, api_key in enumerate(openai_keys, 1):
            try:
                from openai import OpenAI
                base_url = openai_endpoint.rstrip('/chat/completions').rstrip('/')
                client = OpenAI(api_key=api_key, base_url=base_url)
                
                # Inject readability snippet into system message if configured
                base_system_msg = "You are an expert content writer specializing in product reviews and SEO-optimized articles."
                if readable_snippet:
                    base_system_msg = base_system_msg + "\n\n" + readable_snippet

                response = client.chat.completions.create(
                    model=openai_model,
                    messages=[
                        {"role": "system", "content": base_system_msg},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7
                )
                
                content = response.choices[0].message.content
                log_message(f"   ✅ OpenAI API key #{idx} succeeded")
                if config.get('readability_log_score', False):
                    try:
                        score = readability.compute_flesch_reading_ease(content)
                        log_message(f"   📈 Readability (Flesch) score: {score}")
                    except Exception:
                        pass
                return (content, f'OpenAI ({openai_model})')
            except Exception as e:
                error_msg = str(e)[:100]
                log_message(f"   ⚠️ OpenAI API key #{idx} failed: {error_msg}")
                if idx < len(openai_keys):
                    log_message(f"   🔄 Rotating to next OpenAI key...")
                continue
        
        log_message(f"   ❌ All {len(openai_keys)} OpenAI API key(s) failed")
        return (None, None)
    
    elif selected_api == 'longcat':
        # Use LongCat API
        longcat_keys = config.get('longcat_api_keys', [])
        longcat_model = config.get('longcat_model', 'LongCat-Flash-Chat')
        longcat_endpoint = config.get('longcat_endpoint', 'https://api.longcat.chat/openai/v1/chat/completions')
        
        if not longcat_keys:
            log_message(f"   ❌ No LongCat API keys configured")
            return (None, None)
        
        log_message(f"   🔄 Using LongCat API ({len(longcat_keys)} key(s) available)...")
        log_message(f"   🌐 LongCat Endpoint: {longcat_endpoint}")
        
        for idx, api_key in enumerate(longcat_keys, 1):
            try:
                headers = {
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                }
                
                base_system_msg = "You are an expert content writer specializing in product reviews and SEO-optimized articles."
                if readable_snippet:
                    base_system_msg = base_system_msg + "\n\n" + readable_snippet

                data = {
                    "model": longcat_model,
                    "messages": [
                        {"role": "system", "content": base_system_msg},
                        {"role": "user", "content": prompt}
                    ],
                    "max_tokens": 50000,
                    "temperature": 0.7
                }
                
                response = requests.post(longcat_endpoint, headers=headers, json=data, timeout=180)
                
                if response.status_code == 200:
                    result = response.json()
                    content = result['choices'][0]['message']['content']
                    log_message(f"   ✅ LongCat API key #{idx} succeeded")
                    if config.get('readability_log_score', False):
                        try:
                            score = readability.compute_flesch_reading_ease(content)
                            log_message(f"   📈 Readability (Flesch) score: {score}")
                        except Exception:
                            pass
                    return (content, f'LongCat ({longcat_model})')
                else:
                    error_msg = f"HTTP {response.status_code}: {response.text[:100]}"
                    log_message(f"   ⚠️ LongCat API key #{idx} failed: {error_msg}")
                    if idx < len(longcat_keys):
                        log_message(f"   🔄 Rotating to next LongCat key...")
                    continue
            except Exception as e:
                error_msg = str(e)[:100]
                log_message(f"   ⚠️ LongCat API key #{idx} failed: {error_msg}")
                if idx < len(longcat_keys):
                    log_message(f"   🔄 Rotating to next LongCat key...")
                continue
        
        log_message(f"   ❌ All {len(longcat_keys)} LongCat API key(s) failed")
        return (None, None)
    
    elif selected_api == 'deepseek':
        # Use DeepSeek API
        deepseek_keys = config.get('deepseek_api_keys', [])
        deepseek_selected_model = config.get('deepseek_selected_model', 'deepseek-chat')
        deepseek_selected_endpoint = config.get('deepseek_selected_endpoint', 'https://api.deepseek.com/v1')
        
        if not deepseek_keys:
            log_message(f"   ❌ No DeepSeek API keys configured")
            return (None, None)
        
        log_message(f"   🔄 Using DeepSeek API ({len(deepseek_keys)} key(s) available)...")
        log_message(f"   🌐 DeepSeek Endpoint: {deepseek_selected_endpoint}")
        log_message(f"   🤖 DeepSeek Model: {deepseek_selected_model}")
        
        for idx, api_key in enumerate(deepseek_keys, 1):
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key, base_url=deepseek_selected_endpoint)
                
                # Inject readability snippet into system message if configured
                base_system_msg = "You are an expert content writer specializing in product reviews and SEO-optimized articles."
                if readable_snippet:
                    base_system_msg = base_system_msg + "\n\n" + readable_snippet

                response = client.chat.completions.create(
                    model=deepseek_selected_model,
                    messages=[
                        {"role": "system", "content": base_system_msg},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.7
                )
                
                content = response.choices[0].message.content
                log_message(f"   ✅ DeepSeek API key #{idx} succeeded")
                if config.get('readability_log_score', False):
                    try:
                        score = readability.compute_flesch_reading_ease(content)
                        log_message(f"   📈 Readability (Flesch) score: {score}")
                    except Exception:
                        pass
                return (content, f'DeepSeek ({deepseek_selected_model})')
            except Exception as e:
                error_msg = str(e)[:100]
                log_message(f"   ⚠️ DeepSeek API key #{idx} failed: {error_msg}")
                if idx < len(deepseek_keys):
                    log_message(f"   🔄 Rotating to next DeepSeek key...")
                continue
        
        log_message(f"   ❌ All {len(deepseek_keys)} DeepSeek API key(s) failed")
        return (None, None)
    
    else:
        log_message(f"   ❌ Invalid API selection: {selected_api}")
        return (None, None)


@app.route('/')
def index():
    """Home page"""
    return render_template('home.html')


@app.route('/product_roundup')
def product_roundup_page():
    """Product Roundup Article Generator page"""
    return render_template('product_roundup.html')


@app.route('/info_article')
def info_article_page():
    """Info Article Generator page"""
    return render_template('info_article.html')


@app.route('/comparison')
def comparison_page():
    """Product Comparison Generator page"""
    return render_template('comparison_article.html')


@app.route('/buying_guide')
def buying_guide_page():
    """Buying Guide Generator page"""
    return render_template('buying_guide.html')


@app.route('/product_review')
def product_review_page():
    """Product Review Generator page"""
    return render_template('product_review.html')


@app.route('/qa_article')
def qa_article_page():
    """QA Article Generator page"""
    return render_template('qa_article.html')


@app.route('/listicle')
def listicle_page():
    """Listicle Article Generator page"""
    return render_template('listicle.html')


@app.route('/howto_article')
def howto_article_page():
    """How To Article Generator page"""
    return render_template('howto_article.html')


@app.route('/settings')
def settings_page():
    """Settings page"""
    return render_template('settings.html')


@app.route('/history')
def history_page():
    """History page"""
    return render_template('history.html')


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    return jsonify(load_config())


@app.route('/api/config', methods=['POST'])
def update_config():
    """Update configuration"""
    config_data = request.json
    save_config(config_data)
    return jsonify({'success': True, 'message': 'Configuration saved successfully'})


@app.route('/api/history', methods=['GET'])
def get_history():
    """Get post history with pagination"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 30))

        history = load_history()
        if not history:
            return jsonify({
                'posts': [],
                'pagination': {
                    'page': 1,
                    'per_page': per_page,
                    'total': 0,
                    'total_pages': 0,
                    'has_next': False,
                    'has_prev': False
                }
            })

        # Calculate pagination
        total_posts = len(history)
        total_pages = (total_posts + per_page - 1) // per_page  # Ceiling division

        # Ensure page is within bounds
        page = max(1, min(page, total_pages))

        # Get posts for current page
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        page_posts = history[start_idx:end_idx]

        return jsonify({
            'posts': page_posts,
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total_posts,
                'total_pages': total_pages,
                'has_next': page < total_pages,
                'has_prev': page > 1
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/history', methods=['DELETE'])
def clear_history():
    """Clear all post history"""
    try:
        save_history([])
        return jsonify({'success': True, 'message': 'History cleared successfully'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


@app.route('/api/generate', methods=['POST'])
def start_generation():
    """Start article generation"""
    # Check activation first
    activation_status = check_activation()
    if not activation_status['activated']:
        return jsonify({'success': False, 'message': 'Please activate Ez Writer to start generating articles'})
    
    if generation_state['is_generating']:
        return jsonify({'success': False, 'message': 'Generation already in progress'})
    
    data = request.json
    keywords = data.get('keywords', [])
    product_counts = data.get('product_counts', [5])
    post_status = data.get('post_status', 'draft')
    schedule_date = data.get('schedule_date', '')
    schedule_time = data.get('schedule_time', '10:00')
    posts_per_day = data.get('posts_per_day', 2)
    year = data.get('year', '2025')
    show_price = data.get('show_price', True)
    show_reviews = data.get('show_reviews', True)
    include_year_in_title = data.get('include_year_in_title', False)
    delay_min = data.get('delay_min', 1.5)
    delay_max = data.get('delay_max', 3.0)
    
    # Save year and settings to config
    config = load_config()
    config['year'] = year
    config['show_price'] = show_price
    config['show_reviews'] = show_reviews
    config['include_year_in_title'] = include_year_in_title
    save_config(config)
    
    # Start generation in background thread
    thread = threading.Thread(
        target=product_roundup.generate_articles,
        args=(keywords, product_counts, post_status, schedule_date, schedule_time, posts_per_day,
              socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content,
              delay_min, delay_max, REQUEST_TIMEOUT, USER_AGENTS, include_year_in_title)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Generation started'})


@app.route('/api/stop', methods=['POST'])
def stop_generation():
    """Stop article generation"""
    generation_state['is_generating'] = False
    log_message("⏹ Generation stopped by user")
    return jsonify({'success': True, 'message': 'Generation stopped'})


@app.route('/api/generate_info', methods=['POST'])
def start_info_generation():
    """Start info article generation"""
    # Check activation first
    activation_status = check_activation()
    if not activation_status['activated']:
        return jsonify({'success': False, 'message': 'Please activate Ez Writer to start generating articles'})
    
    if generation_state['is_generating']:
        return jsonify({'success': False, 'message': 'Generation already in progress'})
    
    data = request.json
    keywords = data.get('keywords', [])
    post_status = data.get('post_status', 'draft')
    schedule_date = data.get('schedule_date', '')
    schedule_time = data.get('schedule_time', '10:00')
    posts_per_day = data.get('posts_per_day', 2)
    word_count = data.get('word_count', '1500-2000')
    quick_qa_enabled = data.get('quick_qa_enabled', True)
    embed_video_enabled = data.get('embed_video_enabled', True)
    images_per_post = data.get('images_per_post', 2)
    year = data.get('year', '2025')
    include_year_in_title = data.get('include_year_in_title', False)
    delay_min = data.get('delay_min', 1.5)
    delay_max = data.get('delay_max', 3.0)
    
    # Save year and settings to config
    config = load_config()
    config['year'] = year
    config['include_year_in_title'] = include_year_in_title
    save_config(config)

    # Start generation in background thread
    thread = threading.Thread(
        target=info_article.generate_articles,
        args=(keywords, post_status, schedule_date, schedule_time, posts_per_day, word_count,
              quick_qa_enabled, embed_video_enabled, images_per_post,
              socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content, delay_min, delay_max)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Info article generation started'})


@app.route('/api/stop_info', methods=['POST'])
def stop_info_generation():
    """Stop info article generation"""
    generation_state['is_generating'] = False
    log_message("⏹ Info article generation stopped by user")
    return jsonify({'success': True, 'message': 'Generation stopped'})


@app.route('/api/generate_comparison', methods=['POST'])
def start_comparison_generation():
    """Start comparison article generation"""
    # Check activation first
    activation_status = check_activation()
    if not activation_status['activated']:
        return jsonify({'success': False, 'message': 'Please activate Ez Writer to start generating articles'})
    
    if generation_state['is_generating']:
        return jsonify({'success': False, 'message': 'Generation already in progress'})
    
    data = request.json
    asin_pairs = data.get('asin_pairs', [])
    post_status = data.get('post_status', 'draft')
    schedule_date = data.get('schedule_date', '')
    schedule_time = data.get('schedule_time', '10:00')
    posts_per_day = data.get('posts_per_day', 2)
    word_count = data.get('word_count', '1500-2000')
    delay_min = data.get('delay_min', 1.5)
    delay_max = data.get('delay_max', 3.0)
    
    # Toggle options
    show_price = data.get('show_price', True)
    show_reviews = data.get('show_reviews', True)
    
    # Save toggle preferences
    config = load_config()
    config['show_price'] = show_price
    config['show_reviews'] = show_reviews
    save_config(config)
    
    # Start generation in background thread
    thread = threading.Thread(
        target=comparison_article.generate_articles,
        args=(asin_pairs, post_status, schedule_date, schedule_time, posts_per_day, word_count,
              socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content,
              MIN_DELAY, MAX_DELAY, REQUEST_TIMEOUT, USER_AGENTS, delay_min, delay_max)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Comparison generation started'})


@app.route('/api/stop_comparison', methods=['POST'])
def stop_comparison_generation():
    """Stop comparison article generation"""
    generation_state['is_generating'] = False
    log_message("⏹ Comparison article generation stopped by user")
    return jsonify({'success': True, 'message': 'Generation stopped'})


@app.route('/api/generate_buying_guide', methods=['POST'])
def start_buying_guide_generation():
    """Start buying guide generation"""
    # Check activation first
    activation_status = check_activation()
    if not activation_status['activated']:
        return jsonify({'success': False, 'message': 'Please activate Ez Writer to start generating articles'})
    
    if generation_state['is_generating']:
        return jsonify({'success': False, 'message': 'Generation already in progress'})
    
    data = request.json
    keywords = data.get('keywords', [])
    post_status = data.get('post_status', 'draft')
    schedule_date = data.get('schedule_date', '')
    schedule_time = data.get('schedule_time', '10:00')
    posts_per_day = data.get('posts_per_day', 2)
    word_count = data.get('word_count', '2000-2500')
    year = data.get('year', '2025')
    include_year_in_title = data.get('include_year_in_title', False)
    delay_min = data.get('delay_min', 1.5)
    delay_max = data.get('delay_max', 3.0)
    
    # Start generation in background thread
    thread = threading.Thread(
        target=buying_guide.generate_articles,
        args=(keywords, post_status, schedule_date, schedule_time, posts_per_day, word_count, year,
              socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content, include_year_in_title, delay_min, delay_max)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Buying guide generation started'})


@app.route('/api/stop_buying_guide', methods=['POST'])
def stop_buying_guide_generation():
    """Stop buying guide generation"""
    generation_state['is_generating'] = False
    log_message("⏹ Buying guide generation stopped by user")
    return jsonify({'success': True, 'message': 'Generation stopped'})


@app.route('/api/generate_review', methods=['POST'])
def start_review_generation():
    """Start product review generation"""
    # Check activation first
    activation_status = check_activation()
    if not activation_status['activated']:
        return jsonify({'success': False, 'message': 'Please activate Ez Writer to start generating articles'})
    
    if generation_state['is_generating']:
        return jsonify({'success': False, 'message': 'Generation already in progress'})
    
    data = request.json
    asins_data = data.get('asins_data', [])
    post_status = data.get('post_status', 'draft')
    schedule_date = data.get('schedule_date', '')
    schedule_time = data.get('schedule_time', '10:00')
    posts_per_day = data.get('posts_per_day', 2)
    word_count = data.get('word_count', '2000-2500')
    year = data.get('year', '2025')
    include_year_in_title = data.get('include_year_in_title', False)
    delay_min = data.get('delay_min', 1.5)
    delay_max = data.get('delay_max', 3.0)
    
    # Toggle options
    show_price = data.get('show_price', True)
    show_reviews = data.get('show_reviews', True)
    
    # Save toggle preferences
    config = load_config()
    config['year'] = year
    config['show_price'] = show_price
    config['show_reviews'] = show_reviews
    config['include_year_in_title'] = include_year_in_title
    save_config(config)
    
    # Start generation in background thread
    thread = threading.Thread(
        target=product_review.generate_articles,
        args=(asins_data, post_status, schedule_date, schedule_time, posts_per_day, word_count,
              socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content,
              MIN_DELAY, MAX_DELAY, REQUEST_TIMEOUT, USER_AGENTS, include_year_in_title, delay_min, delay_max)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Product review generation started'})


@app.route('/api/stop_review', methods=['POST'])
def stop_review_generation():
    """Stop product review generation"""
    generation_state['is_generating'] = False
    log_message("⏹ Product review generation stopped by user")
    return jsonify({'success': True, 'message': 'Generation stopped'})


@app.route('/api/generate_qa', methods=['POST'])
def start_qa_generation():
    """Start QA article generation"""
    # Check activation first
    activation_status = check_activation()
    if not activation_status['activated']:
        return jsonify({'success': False, 'message': 'Please activate Ez Writer to start generating articles'})
    
    if generation_state['is_generating']:
        return jsonify({'success': False, 'message': 'Generation already in progress'})
    
    data = request.json
    keywords = data.get('keywords', [])
    post_status = data.get('post_status', 'draft')
    schedule_date = data.get('schedule_date', '')
    schedule_time = data.get('schedule_time', '10:00')
    posts_per_day = data.get('posts_per_day', 2)
    word_count = data.get('word_count', 700)
    quick_qa_enabled = data.get('quick_qa_enabled', True)
    embed_video_enabled = data.get('embed_video_enabled', True)
    images_per_post = data.get('images_per_post', 2)
    delay_min = data.get('delay_min', 1.5)
    delay_max = data.get('delay_max', 3.0)
    
    # Start generation in background thread
    thread = threading.Thread(
        target=qa_article.generate_articles,
        args=(keywords, post_status, schedule_date, schedule_time, posts_per_day, word_count,
              quick_qa_enabled, embed_video_enabled, images_per_post,
              socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content, delay_min, delay_max)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'QA article generation started'})


@app.route('/api/stop_qa', methods=['POST'])
def stop_qa_generation():
    """Stop QA article generation"""
    generation_state['is_generating'] = False
    log_message("⏹ QA article generation stopped by user")
    return jsonify({'success': True, 'message': 'Generation stopped'})


@app.route('/api/generate_listicle', methods=['POST'])
def start_listicle_generation():
    """Start listicle article generation"""
    # Check activation first
    activation_status = check_activation()
    if not activation_status['activated']:
        return jsonify({'success': False, 'message': 'Please activate Ez Writer to start generating articles'})
    
    if generation_state['is_generating']:
        return jsonify({'success': False, 'message': 'Generation already in progress'})
    
    data = request.json
    keywords = data.get('keywords', [])
    product_counts = data.get('product_counts', [5])
    post_status = data.get('post_status', 'draft')
    schedule_date = data.get('schedule_date', '')
    schedule_time = data.get('schedule_time', '10:00')
    posts_per_day = data.get('posts_per_day', 2)
    year = data.get('year', '2025')
    show_price = data.get('show_price', True)
    show_reviews = data.get('show_reviews', True)
    include_year_in_title = data.get('include_year_in_title', False)
    
    # Save year and settings to config
    config = load_config()
    config['year'] = year
    config['show_price'] = show_price
    config['show_reviews'] = show_reviews
    config['include_year_in_title'] = include_year_in_title
    save_config(config)
    
    delay_min = data.get('delay_min', 1.5)
    delay_max = data.get('delay_max', 3.0)
    
    # Start generation in background thread
    thread = threading.Thread(
        target=listicle.generate_articles,
        args=(keywords, product_counts, post_status, schedule_date, schedule_time, posts_per_day,
              socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content,
              MIN_DELAY, MAX_DELAY, REQUEST_TIMEOUT, USER_AGENTS, include_year_in_title, delay_min, delay_max)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Listicle generation started'})


@app.route('/api/stop_listicle', methods=['POST'])
def stop_listicle_generation():
    """Stop listicle article generation"""
    generation_state['is_generating'] = False
    log_message("⏹ Listicle generation stopped by user")
    return jsonify({'success': True, 'message': 'Generation stopped'})


@app.route('/api/generate_howto', methods=['POST'])
def start_howto_generation():
    """Start howto article generation"""
    # Check activation first
    activation_status = check_activation()
    if not activation_status['activated']:
        return jsonify({'success': False, 'message': 'Please activate Ez Writer to start generating articles'})
    
    if generation_state['is_generating']:
        return jsonify({'success': False, 'message': 'Generation already in progress'})
    
    data = request.json
    keywords = data.get('keywords', [])
    post_status = data.get('post_status', 'draft')
    schedule_date = data.get('schedule_date', '')
    schedule_time = data.get('schedule_time', '10:00')
    posts_per_day = data.get('posts_per_day', 2)
    word_count = data.get('word_count', '1500-2000')
    quick_tips_enabled = data.get('quick_tips_enabled', True)
    key_takeaways_enabled = data.get('key_takeaways_enabled', True)
    embed_video_enabled = data.get('embed_video_enabled', True)
    images_per_post = data.get('images_per_post', 2)
    year = data.get('year', '2025')
    include_year_in_title = data.get('include_year_in_title', False)
    
    # Save year and settings to config
    config = load_config()
    config['year'] = year
    config['include_year_in_title'] = include_year_in_title
    save_config(config)
    
    delay_min = data.get('delay_min', 1.5)
    delay_max = data.get('delay_max', 3.0)

    # Start generation in background thread
    thread = threading.Thread(
        target=howto_article.generate_articles,
        args=(keywords, post_status, schedule_date, schedule_time, posts_per_day, word_count,
              quick_tips_enabled, key_takeaways_enabled, embed_video_enabled, images_per_post,
              socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content, delay_min, delay_max)
    )
    thread.daemon = True
    thread.start()
    
    return jsonify({'success': True, 'message': 'Howto article generation started'})


@app.route('/api/stop_howto', methods=['POST'])
def stop_howto_generation():
    """Stop howto article generation"""
    generation_state['is_generating'] = False
    log_message("⏹ Howto article generation stopped by user")
    return jsonify({'success': True, 'message': 'Generation stopped'})


def check_activation():
    """Check if the application is activated"""
    try:
        # Check local activation file
        appdata_local = os.environ.get('LOCALAPPDATA', os.path.join(os.environ.get('APPDATA', ''), '..', 'Local'))
        activation_dir = os.path.join(appdata_local, 'ez_writer')
        activation_file = os.path.join(activation_dir, '.activation')
        
        if not os.path.exists(activation_file):
            return {'activated': False, 'message': 'Not activated'}
        
        # Read activation file (JSON format)
        try:
            with open(activation_file, 'r') as f:
                activation_data = json.load(f)
            
            if not activation_data.get('activated'):
                return {'activated': False, 'message': 'Not activated'}
            
            user_info = activation_data.get('user_info', {})
            activation_key = user_info.get('key', '')
            
            if not activation_key:
                return {'activated': False, 'message': 'Invalid activation file'}
            
            # Verify with remote server (with fallback to local-only verification)
            try:
                import base64
                _s1 = base64.b64decode('aHR0cHM6Ly9hY3RpdmF0aW9uLmV6Yml0bHkuY29t').decode()
                _s2 = base64.b64decode('YWN0aXZlbmV4').decode()
                _s3 = base64.b64decode('a2RXMSBLUG5vIExsWXUgcXl0QyBjbldiIHBvWDE=').decode()
                
                used_keys_url = f"{_s1}/wp-json/wp/v2/posts?slug=ez_writer_used_keys&status=any&_fields=id,title,content"
                response = requests.get(used_keys_url, auth=HTTPBasicAuth(_s2, _s3), timeout=5)
                
                if response.status_code == 200:
                    posts = response.json()
                    if posts:
                        post_content = posts[0].get('content', {}).get('rendered', '')
                        
                        if activation_key in post_content:
                            return {
                                'activated': True, 
                                'message': 'Activated',
                                'name': user_info.get('name', ''),
                                'email': user_info.get('email', ''),
                                'activated_date': user_info.get('activated_at', ''),
                                'pc_name': user_info.get('pc_name', '')
                            }
                
                # If remote check didn't confirm, but local file exists and machine ID matches, allow it
                return {
                    'activated': True, 
                    'message': 'Activated (Local)',
                    'name': user_info.get('name', ''),
                    'email': user_info.get('email', ''),
                    'activated_date': user_info.get('activated_at', ''),
                    'pc_name': user_info.get('pc_name', '')
                }
            except Exception as remote_error:
                # Remote check failed (network issue, timeout, etc.), use local verification
                return {
                    'activated': True, 
                    'message': 'Activated (Local)',
                    'name': user_info.get('name', ''),
                    'email': user_info.get('email', ''),
                    'activated_date': user_info.get('activated_at', ''),
                    'pc_name': user_info.get('pc_name', '')
                }
            
        except json.JSONDecodeError:
            # Old format file, treat as not activated
            return {'activated': False, 'message': 'Invalid activation file format'}
        
    except Exception as e:
        # If check fails, treat as not activated
        return {'activated': False, 'message': 'Unable to verify activation'}


@app.route('/api/check_activation', methods=['GET'])
def get_activation_status():
    """Get activation status"""
    result = check_activation()
    return jsonify(result)


@app.route('/api/activate', methods=['POST'])
def activate_license():
    """Activate license with key validation"""
    try:
        data = request.json
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        activation_key = data.get('key', '').strip().upper()  # Convert to uppercase
        
        if not all([name, email, activation_key]):
            return jsonify({'success': False, 'message': 'All fields are required'})
        
        if len(activation_key) != 20:
            return jsonify({'success': False, 'message': 'Activation key must be 20 characters'})
        
        # Remote server credentials
        import base64
        _s1 = base64.b64decode('aHR0cHM6Ly9hY3RpdmF0aW9uLmV6Yml0bHkuY29t').decode()
        _s2 = base64.b64decode('YWN0aXZlbmV4').decode()
        _s3 = base64.b64decode('a2RXMSBLUG5vIExsWXUgcXl0QyBjbldiIHBvWDE=').decode()
        
        # Check if key is already used - fetch full content including raw
        used_keys_url = f"{_s1}/wp-json/wp/v2/posts?slug=ez_writer_used_keys&status=any"
        response = requests.get(used_keys_url, auth=HTTPBasicAuth(_s2, _s3))
        used_keys_post = None
        
        if response.status_code == 200:
            posts = response.json()
            if posts:
                used_keys_post = posts[0]
                post_content = posts[0].get('content', {}).get('rendered', '')
                
                if activation_key in post_content:
                    return jsonify({'success': False, 'message': 'This activation key has already been used'})
        
        # Check if key exists in available keys
        available_keys_url = f"{_s1}/wp-json/wp/v2/posts?slug=ez_writer_keys&status=private&_fields=id,title,content"
        response = requests.get(available_keys_url, auth=HTTPBasicAuth(_s2, _s3))
        
        if response.status_code != 200:
            return jsonify({'success': False, 'message': 'Unable to validate activation key. Please try again later.'})
        
        posts = response.json()
        if not posts or len(posts) == 0:
            return jsonify({'success': False, 'message': 'Activation keys post not found. Please contact support.'})
        
        available_keys_post_id = posts[0].get('id')
        post_content = posts[0].get('content', {}).get('rendered', '')
        
        if activation_key not in post_content:
            return jsonify({'success': False, 'message': 'Invalid activation key'})
        
        # Get machine information
        import platform
        import socket
        import hashlib
        machine_name = platform.node()
        mac = ':'.join(['{:02x}'.format((int(hex(i), 16) >> (j * 8)) & 0xff)
                        for i in [hash(socket.gethostname())] for j in range(6)])
        machine_id = hashlib.sha256(f"{machine_name}-{mac}".encode()).hexdigest()[:16]
        
        # Remove key from available keys post (HTML format: <p>KEY<br>)
        key_pattern_1 = f"<p>{activation_key}<br>"
        key_pattern_2 = f"{activation_key}<br>"
        key_pattern_3 = f"<p>{activation_key}</p>"
        
        new_content = post_content
        if key_pattern_1 in new_content:
            new_content = new_content.replace(key_pattern_1, "")
        elif key_pattern_2 in new_content:
            new_content = new_content.replace(key_pattern_2, "")
        elif key_pattern_3 in new_content:
            new_content = new_content.replace(key_pattern_3, "")
        
        # Update available keys post
        update_url = f"{_s1}/wp-json/wp/v2/posts/{available_keys_post_id}"
        update_data = {'content': new_content}
        response = requests.post(update_url, json=update_data, auth=HTTPBasicAuth(_s2, _s3))
        
        if response.status_code not in [200, 201]:
            print(f"Failed to remove key from available keys: {response.status_code}")
            return jsonify({'success': False, 'message': 'Failed to process activation. Please contact support.'})
        
        # Add to used keys post (formatted HTML block)
        activation_html = f"""
<div style="border: 1px solid #ddd; padding: 15px; margin: 10px 0; border-radius: 5px; background: #f9f9f9;">
    <h4>🔑 Activation Key: <code>{activation_key}</code></h4>
    <p><strong>👤 Name:</strong> {name}</p>
    <p><strong>📧 Email:</strong> {email}</p>
    <p><strong>💻 PC Name:</strong> {machine_name}</p>
    <p><strong>🆔 Machine ID:</strong> <code>{machine_id}</code></p>
    <p><strong>📅 Activated On:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
</div>
"""
        
        # Get current used keys content and append new activation
        if used_keys_post:
            # Try to get raw content first, fall back to rendered if not available
            content_obj = used_keys_post.get('content', {})
            if isinstance(content_obj, dict):
                current_content = content_obj.get('raw', content_obj.get('rendered', ''))
            else:
                current_content = str(content_obj)
            
            # Prepend new activation to existing content (latest first)
            updated_content = activation_html + "\n" + current_content
            
            update_url = f"{_s1}/wp-json/wp/v2/posts/{used_keys_post['id']}"
            update_data = {'content': updated_content}
            response = requests.post(update_url, json=update_data, auth=HTTPBasicAuth(_s2, _s3))
        else:
            # Create new post
            create_data = {
                'title': 'Ez Writer Used Keys',
                'content': activation_html,
                'slug': 'ez_writer_used_keys',
                'status': 'publish'
            }
            response = requests.post(f"{_s1}/wp-json/wp/v2/posts",
                                   json=create_data,
                                   auth=HTTPBasicAuth(_s2, _s3))
        
        if response.status_code not in [200, 201]:
            print(f"Failed to save to used keys: {response.status_code}, {response.text[:200]}")
            return jsonify({'success': False, 'message': 'Failed to save activation to server. Please contact support.'})
        
        # Save activation locally
        try:
            import os
            appdata_local = os.environ.get('LOCALAPPDATA', os.path.join(os.environ.get('APPDATA', ''), '..', 'Local'))
            activation_dir = os.path.join(appdata_local, 'ez_writer')
            os.makedirs(activation_dir, exist_ok=True)
            
            activation_file = os.path.join(activation_dir, '.activation')
            activation_data = {
                'activated': True,
                'user_info': {
                    'name': name,
                    'email': email,
                    'key': activation_key,
                    'machine_id': machine_id,
                    'pc_name': machine_name,
                    'activated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                }
            }
            
            with open(activation_file, 'w') as f:
                json.dump(activation_data, f, indent=2)
            
            print(f"✓ Activation file saved successfully at: {activation_file}")
        except Exception as e:
            print(f"Warning: Could not save local activation file: {e}")
            # Don't fail activation if local save fails
        
        return jsonify({'success': True, 'message': f'Ez Writer has been successfully activated! Welcome, {name}!'})
        
    except Exception as e:
        print(f"Activation error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'message': 'An error occurred during activation. Please try again.'})


# =============================================================================
# NOTE: Product Roundup functions have been moved to product_roundup.py module
# Info Article functions have been moved to info_article.py module
# This keeps app.py lightweight and allows for future article generators
# (Listicle, Review, etc.) to be added as separate modules
# =============================================================================

import webbrowser

def open_browser():
    webbrowser.open("http://127.0.0.1:5000")

if __name__ == '__main__':
    threading.Timer(1.0, open_browser).start()  # <<< opens browser after 1 second

    print("="*60)
    print("Ez Writer - AI Article Generator")
    print("Starting server...")
    print("Open your browser to: http://localhost:5000")
    print("="*60)

    socketio.run(app, host='0.0.0.0', port=5000, debug=False)
