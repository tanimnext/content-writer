# Ez Writer - AI Article Generator

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.9+-green.svg)
![Flask](https://img.shields.io/badge/flask-3.1.0-lightgrey.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

**Ez Writer** is a powerful Flask-based web application that automates the creation of SEO-optimized articles using AI. Generate product roundups, buying guides, comparisons, reviews, listicles, how-to guides, and informational articles with just a few clicks.

![Ez Writer Dashboard](https://via.placeholder.com/800x400/4A90E2/FFFFFF?text=Ez+Writer+Dashboard)

## ✨ Features

### 🎯 Multiple Article Types
- **Product Roundups** - Amazon product integration with affiliate links
- **Buying Guides** - Comprehensive product category guides
- **Product Comparisons** - Side-by-side product analysis
- **Product Reviews** - Detailed single product reviews
- **Listicles** - Engaging list-based articles
- **How-To Articles** - Step-by-step instructional content
- **Q&A Articles** - Question and answer format
- **Informational Articles** - General knowledge content

### 🤖 AI Provider Support
- **Google Gemini** (gemini-2.5-flash)
- **OpenAI** (GPT-4)
- **LongCat** (LongCat-Flash-Chat)
- **DeepSeek** (deepseek-chat)
- Automatic API key rotation for reliability

### 📝 WordPress Integration
- Direct posting to WordPress sites
- Multiple site management
- Draft/Publish/Schedule options
- Automatic media uploads
- Featured image support

### 🎨 Advanced Features
- Amazon affiliate integration
- Readability optimization (Flesch Reading Ease)
- YouTube video embedding
- Automatic image generation and downloads
- Post scheduling with customizable intervals
- Generation history tracking
- Real-time progress monitoring via WebSocket

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- Windows OS (for batch file execution)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ez-writer.git
   cd ez-writer
   ```

2. **Install dependencies**
   ```bash
   pip install -r ez_writer/requirements.txt
   ```

3. **Run the application**
   ```bash
   # Windows
   run_ez_writer.bat
   
   # Or manually
   python ez_writer/app.py
   ```

4. **Access the web interface**
   ```
   Open your browser to http://localhost:5000
   ```

## ⚙️ Configuration

### First-Time Setup

1. Navigate to **Settings** page in the web interface
2. Configure your AI API keys:
   - Add Gemini API key(s)
   - Add OpenAI API key(s) (optional)
   - Add LongCat API key(s) (optional)
   - Add DeepSeek API key(s) (optional)

3. Configure WordPress:
   - Add your WordPress site URL
   - Enter username
   - Generate and add Application Password

4. Set Amazon Affiliate Tag (for product articles)

5. (Optional) Add YouTube API key for video embedding

### Configuration File

Settings are stored in `ez_writer/app_config.json` (auto-generated on first run). This file contains sensitive data and is excluded from version control.

## 📖 Usage

### Generating Articles

1. **Select Article Type** from the navigation menu
2. **Enter Keywords** or ASINs (for product articles)
3. **Configure Options**:
   - Word count
   - Number of products (for roundups)
   - Post status (Draft/Publish/Schedule)
   - Scheduling options
4. **Click Generate** and monitor progress in real-time

### Example: Product Roundup

```
1. Go to "Product Roundup" page
2. Enter keyword: "wireless headphones"
3. Select number of products: 5
4. Choose post status: "Draft"
5. Click "Generate Article"
6. Monitor progress in real-time
7. Article posted to WordPress automatically
```

## 🏗️ Project Structure

```
Content Writing Automation/
├── ez_writer/                  # Main application
│   ├── app.py                  # Flask app & routing
│   ├── product_roundup.py      # Product roundup generator
│   ├── buying_guide.py         # Buying guide generator
│   ├── comparison_article.py   # Comparison generator
│   ├── product_review.py       # Review generator
│   ├── listicle.py             # Listicle generator
│   ├── howto_article.py        # How-to generator
│   ├── qa_article.py           # Q&A generator
│   ├── info_article.py         # Info article generator
│   ├── readability.py          # Readability module
│   ├── requirements.txt        # Dependencies
│   ├── templates/              # HTML templates
│   ├── static/                 # CSS, JS, images
│   └── images/                 # Generated images
├── run_ez_writer.bat           # Windows launcher
├── clear_images.bat            # Image cleanup utility
├── .gitignore                  # Git ignore rules
├── README.md                   # This file
└── CLAUDE.MD                   # Detailed documentation
```

## 🛠️ Technology Stack

- **Backend**: Flask 3.1.0, Flask-SocketIO 5.4.1
- **AI/ML**: Google Generative AI, OpenAI
- **Parsing**: BeautifulSoup4, lxml
- **Image Processing**: Pillow, bing-image-urls
- **HTTP**: Requests
- **Production**: Gunicorn, Eventlet

## 📊 Features in Detail

### Readability Optimization

Enable readability optimization to:
- Target specific reading levels (Grade 6-10, Adult Simple)
- Optimize sentence length
- Improve Flesch Reading Ease scores
- Add conversational tone

### API Rate Limiting

- Configurable delays between requests (1.5-3.5s default)
- User agent rotation (17+ user agents)
- Automatic retry logic with exponential backoff
- API key rotation for reliability

### WordPress Integration

- Supports multiple WordPress sites
- Automatic media library uploads
- Featured image assignment
- Post scheduling with intervals
- Category and tag support

## 🔒 Security

- API keys stored in local configuration (not in repository)
- WordPress credentials encrypted
- Environment variable support
- Gitignore for sensitive files

**Important**: Never commit `app_config.json` or any files containing API keys!

## 🐛 Troubleshooting

### Common Issues

**API Key Errors**
- Verify keys in Settings page
- Check API quotas and billing
- Ensure correct endpoint URLs

**WordPress Connection Failed**
- Verify site URL includes https://
- Check application password is correct
- Ensure WordPress REST API is enabled

**Image Download Failures**
- Check internet connection
- Verify Bing Image Search access
- Check disk space in images/ folder

See [CLAUDE.MD](CLAUDE.MD) for detailed troubleshooting guide.

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Gemini API
- OpenAI API
- LongCat API
- DeepSeek API
- Flask Framework
- WordPress REST API

## 📧 Support

For issues, questions, or feature requests:
- Open an issue on GitHub
- Check [CLAUDE.MD](CLAUDE.MD) for detailed documentation
- Review the troubleshooting section

---

**Made with ❤️ for content creators**

**Version**: 1.0.0  
**Last Updated**: December 2025
