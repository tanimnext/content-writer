# Quick Setup Guide

This guide will help you get Ez Writer up and running quickly.

## Prerequisites

- Python 3.9 or higher
- Git (for cloning the repository)
- A WordPress site (optional, for auto-posting)
- At least one AI API key (Gemini, OpenAI, LongCat, or DeepSeek)

## Installation Steps

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/ez-writer.git
cd ez-writer
```

### 2. Install Dependencies

**Option A: Using pip (recommended)**
```bash
pip install -r ez_writer/requirements.txt
```

**Option B: Using virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r ez_writer/requirements.txt
```

### 3. First Run

**Windows:**
```bash
run_ez_writer.bat
```

**Linux/Mac:**
```bash
python ez_writer/app.py
```

The application will start on `http://localhost:5000`

### 4. Initial Configuration

1. Open your browser to `http://localhost:5000`
2. Click on **Settings** in the navigation menu
3. Configure the following:

#### AI API Keys (Required)

**Google Gemini** (Recommended - Free tier available):
- Go to https://makersuite.google.com/app/apikey
- Create an API key
- Add it to the "Gemini API Keys" section
- Click "Add Key"

**OpenAI** (Optional):
- Go to https://platform.openai.com/api-keys
- Create an API key
- Add it to the "OpenAI API Keys" section

**LongCat** (Optional):
- Sign up at https://longcat.chat
- Get your API key
- Add it to the "LongCat API Keys" section

**DeepSeek** (Optional):
- Sign up at https://platform.deepseek.com
- Get your API key
- Add it to the "DeepSeek API Keys" section

#### WordPress Configuration (Optional)

1. **Get WordPress Application Password**:
   - Log into your WordPress admin panel
   - Go to Users → Profile
   - Scroll to "Application Passwords"
   - Enter a name (e.g., "Ez Writer")
   - Click "Add New Application Password"
   - Copy the generated password

2. **Add WordPress Site**:
   - Site Name: Any name you want
   - Site URL: Your WordPress site URL (e.g., `https://yoursite.com`)
   - Username: Your WordPress username
   - App Password: Paste the application password

3. Click **Save Configuration**

#### Amazon Affiliate Tag (Optional)

If you want to generate product articles with affiliate links:
- Enter your Amazon Associate tag (e.g., `yourtag-20`)
- Click "Add Tag"

### 5. Generate Your First Article

1. **Select Article Type** from the navigation menu (e.g., "Info Article")
2. **Enter a keyword** (e.g., "how to make coffee")
3. **Configure options**:
   - Word count: 1500-2000
   - Post status: Draft (for testing)
4. **Click "Generate Article"**
5. Monitor the progress in real-time

### 6. Check Results

- If WordPress is configured: Check your WordPress admin → Posts → Drafts
- View generation history: Click "History" in the navigation menu

## Common Issues

### "No API keys configured"
- Make sure you've added at least one AI API key in Settings
- Click "Save Configuration" after adding keys

### "WordPress connection failed"
- Verify your WordPress URL includes `https://`
- Check that the application password is correct
- Ensure WordPress REST API is enabled

### "Module not found" errors
- Make sure all dependencies are installed: `pip install -r ez_writer/requirements.txt`
- Check that you're using Python 3.9 or higher

## Next Steps

- Explore different article types
- Configure readability optimization in Settings
- Set up scheduled posting
- Check out [CLAUDE.MD](CLAUDE.MD) for detailed documentation
- Read [CONTRIBUTING.md](CONTRIBUTING.md) if you want to contribute

## Getting Help

- Check the [README.md](README.md) for detailed information
- Review [CLAUDE.MD](CLAUDE.MD) for technical documentation
- Open an issue on GitHub for bugs or questions

## Tips for Best Results

1. **Start with Draft mode** to review articles before publishing
2. **Use specific keywords** for better AI-generated content
3. **Enable readability optimization** for more accessible content
4. **Add multiple API keys** for better reliability
5. **Test with different AI providers** to find what works best for you

Happy writing! 🚀
