# Ez Writer - AI Article Generator

## Project Overview

**Ez Writer** is a powerful Flask-based web application that automates the creation of SEO-optimized articles using AI. It supports multiple AI providers (Gemini, OpenAI, LongCat, DeepSeek) and can generate various types of content including product roundups, buying guides, comparison articles, reviews, listicles, how-to guides, and informational articles.

### Key Features

- **Multiple Article Types**: 
  - Product Roundups (Amazon product integration)
  - Buying Guides
  - Product Comparisons
  - Product Reviews
  - Listicles
  - How-To Articles
  - Q&A Articles
  - Informational Articles

- **AI Provider Support**:
  - Google Gemini (gemini-2.5-flash)
  - OpenAI (GPT-4)
  - LongCat (LongCat-Flash-Chat)
  - DeepSeek (deepseek-chat)
  - API key rotation for reliability

- **WordPress Integration**:
  - Direct posting to WordPress sites
  - Multiple site management
  - Draft/Publish/Schedule options
  - Automatic media uploads
  - Featured image support

- **Advanced Features**:
  - Amazon affiliate integration
  - Readability optimization (Flesch Reading Ease)
  - YouTube video embedding
  - Automatic image generation and downloads
  - Post scheduling with customizable intervals
  - Generation history tracking
  - Real-time progress monitoring via WebSocket

## Project Structure

```
Content Writing Automation/
├── ez_writer/                      # Main application directory
│   ├── app.py                      # Flask application & routing
│   ├── product_roundup.py          # Product roundup generator
│   ├── buying_guide.py             # Buying guide generator
│   ├── comparison_article.py       # Comparison article generator
│   ├── product_review.py           # Product review generator
│   ├── listicle.py                 # Listicle generator
│   ├── howto_article.py            # How-to article generator
│   ├── qa_article.py               # Q&A article generator
│   ├── info_article.py             # Info article generator
│   ├── readability.py              # Readability optimization module
│   ├── requirements.txt            # Python dependencies
│   ├── app_config.json             # Application configuration (not in repo)
│   ├── posts_history.json          # Generation history (not in repo)
│   ├── templates/                  # HTML templates
│   │   ├── base.html               # Base template
│   │   ├── home.html               # Homepage
│   │   ├── settings.html           # Settings page
│   │   ├── history.html            # History page
│   │   ├── product_roundup.html    # Product roundup interface
│   │   ├── buying_guide.html       # Buying guide interface
│   │   ├── comparison_article.html # Comparison interface
│   │   ├── product_review.html     # Review interface
│   │   ├── listicle.html           # Listicle interface
│   │   ├── howto_article.html      # How-to interface
│   │   ├── qa_article.html         # Q&A interface
│   │   └── info_article.html       # Info article interface
│   ├── static/                     # Static assets (CSS, JS, images)
│   └── images/                     # Generated/downloaded images
├── pyembd-3139/                    # Embedded Python environment
├── run_ez_writer.bat               # Windows launcher script
├── clear_images.bat                # Image cleanup utility
└── README.md                       # Project documentation

```

## Technology Stack

### Backend
- **Flask 3.1.0**: Web framework
- **Flask-SocketIO 5.4.1**: Real-time WebSocket communication
- **Requests 2.32.3**: HTTP client for API calls
- **BeautifulSoup4 4.12.3**: HTML/XML parsing
- **lxml 5.3.0**: XML/HTML parser

### AI/ML
- **google-generativeai 0.8.3**: Google Gemini API
- **openai 1.57.4**: OpenAI API (also used for DeepSeek)

### Image Processing
- **Pillow 10.4.0**: Image manipulation
- **bing-image-urls 0.1.5**: Image search and download

### Utilities
- **python-dateutil 2.9.0**: Date/time utilities
- **gunicorn 23.0.0**: Production WSGI server
- **eventlet 0.37.0**: Concurrent networking

## Architecture

### Modular Design

The application follows a modular architecture where each article type has its own dedicated module:

1. **app.py** (Main Application):
   - Flask app initialization and routing
   - Configuration management
   - History tracking
   - AI content generation orchestration
   - WebSocket event handling

2. **Article Generator Modules**:
   - Each module handles a specific article type
   - Amazon product scraping (where applicable)
   - AI-powered content generation
   - Image processing and downloads
   - WordPress posting and media uploads

3. **Helper Modules**:
   - `readability.py`: Flesch Reading Ease optimization
   - User agent rotation for web scraping
   - Request retry logic with exponential backoff

### AI Content Generation Flow

```
User Input → Configuration Loading → AI Provider Selection
    ↓
API Key Rotation → Content Generation → Readability Check
    ↓
WordPress Formatting → Media Upload → Post Publishing
    ↓
History Logging → User Notification
```

## Configuration

The application uses `app_config.json` for storing:

- AI API keys and endpoints
- WordPress site credentials
- Amazon affiliate tags
- YouTube API keys
- Readability preferences
- Default settings

**Note**: Configuration files containing sensitive data are excluded from version control.

## Installation & Setup

### Prerequisites
- Windows OS (for batch file execution)
- Python 3.9+ (embedded in `pyembd-3139/`)

### Quick Start

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd "Content Writing Automation"
   ```

2. **Install dependencies** (if not using embedded Python):
   ```bash
   pip install -r ez_writer/requirements.txt
   ```

3. **Configure the application**:
   - Run the application once to generate `app_config.json`
   - Navigate to Settings page
   - Add your API keys (Gemini, OpenAI, etc.)
   - Configure WordPress site(s)
   - Set Amazon affiliate tag(s)

4. **Run the application**:
   ```bash
   # Windows
   run_ez_writer.bat
   
   # Or manually
   python ez_writer/app.py
   ```

5. **Access the web interface**:
   - Open browser to `http://localhost:5000`

## Usage Guide

### Generating Articles

1. **Select Article Type**: Choose from the navigation menu
2. **Enter Keywords**: Provide topic keywords or ASINs
3. **Configure Options**:
   - Word count
   - Number of products (for roundups)
   - Post status (Draft/Publish/Schedule)
   - Scheduling options
4. **Generate**: Click generate and monitor progress in real-time

### WordPress Integration

- Configure multiple WordPress sites in Settings
- Select target site before generation
- Posts are automatically formatted with:
  - SEO-optimized titles
  - Proper heading structure
  - Featured images
  - Affiliate links (where applicable)

### Readability Optimization

Enable in Settings to:
- Target specific reading levels (Grade 6-10, Adult Simple)
- Optimize sentence length
- Improve Flesch Reading Ease scores
- Add conversational tone

## API Rate Limiting & Best Practices

- **Request Delays**: Configurable delays (1.5-3.5s default) between requests
- **User Agent Rotation**: 17+ user agents to avoid detection
- **Retry Logic**: 3 retries with exponential backoff
- **Key Rotation**: Automatic rotation through multiple API keys
- **Timeout Handling**: 30-second request timeout

## Development Notes

### Adding New Article Types

1. Create new module in `ez_writer/` (e.g., `new_article_type.py`)
2. Implement `generate_articles()` function
3. Add route in `app.py`
4. Create template in `templates/`
5. Add navigation link in `base.html`

### Modifying AI Prompts

Each article generator module contains prompt templates. Modify these to:
- Change article structure
- Adjust tone and style
- Add/remove sections
- Customize formatting

### Database/Storage

Currently uses JSON files for:
- Configuration (`app_config.json`)
- History (`posts_history.json`)

Consider migrating to SQLite/PostgreSQL for:
- Better concurrent access
- Query capabilities
- Scalability

## Security Considerations

### Sensitive Data
- API keys stored in `app_config.json` (excluded from Git)
- WordPress credentials stored encrypted
- Never commit configuration files

### Best Practices
- Use environment variables for production
- Implement rate limiting
- Add authentication for web interface
- Use HTTPS in production
- Regular dependency updates

## Troubleshooting

### Common Issues

1. **API Key Errors**:
   - Verify keys in Settings
   - Check API quotas
   - Ensure correct endpoint URLs

2. **WordPress Connection Failed**:
   - Verify site URL (include https://)
   - Check application password
   - Ensure WordPress REST API is enabled

3. **Image Download Failures**:
   - Check internet connection
   - Verify Bing Image Search access
   - Check disk space in `images/` folder

4. **Generation Stops Unexpectedly**:
   - Check logs for errors
   - Verify AI API quotas
   - Check WordPress site accessibility

### Logs

Real-time logs are displayed in the web interface during generation. Check for:
- API errors
- Network timeouts
- WordPress posting failures
- Image processing issues

## Future Enhancements

- [ ] Database integration (SQLite/PostgreSQL)
- [ ] User authentication system
- [ ] Multi-language support
- [ ] Custom prompt templates
- [ ] Bulk import from CSV
- [ ] Analytics dashboard
- [ ] SEO score calculator
- [ ] Content calendar
- [ ] A/B testing for titles
- [ ] Image optimization
- [ ] Video content generation
- [ ] Social media integration

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

[Specify your license here - e.g., MIT, GPL, etc.]

## Credits

- **AI Providers**: Google Gemini, OpenAI, LongCat, DeepSeek
- **Web Framework**: Flask
- **Image Search**: Bing Image URLs
- **WordPress**: REST API

## Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Check existing documentation
- Review troubleshooting section

---

**Version**: 1.0.0  
**Last Updated**: December 2025  
**Maintained by**: [Your Name/Organization]
