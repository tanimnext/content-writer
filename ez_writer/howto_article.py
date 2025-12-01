"""
How To Article Module - How To Article Generator
===============================================

This module handles all how to article generation functions.
Based on the info-post-script module with Bing images and YouTube integration.
"""

import os
import re
import time
import random
import requests
import io
import base64
from bs4 import BeautifulSoup
import readability
from datetime import datetime, timedelta
from requests.auth import HTTPBasicAuth
from PIL import Image, ImageDraw, ImageFont
from typing import List, Dict, Optional, Tuple
from bing_image_urls import bing_image_urls


def generate_articles(keywords, post_status, schedule_date, schedule_time, posts_per_day, word_count,
                     quick_tips_enabled, key_takeaways_enabled, embed_video_enabled, images_per_post,
                     socketio, generation_state, load_config, save_history, load_history, log_message, generate_ai_content, delay_min=1.5, delay_max=3.0):
    """Generate how to articles in background"""
    try:
        generation_state['is_generating'] = True
        generation_state['progress'] = 0
        generation_state['current_article'] = 0
        generation_state['total_articles'] = len(keywords)
        generation_state['logs'] = []
        
        # Load config
        app_config = load_config()
        
        log_message(f"🚀 Starting generation of {len(keywords)} how to articles")
        log_message(f"📝 Target word count: {word_count} words")
        log_message(f"🖼️ Images per post: {images_per_post}")
        log_message(f"❓ Quick Tips: {'Enabled' if quick_tips_enabled else 'Disabled'}")
        log_message(f"🎯 Key Takeaways: {'Enabled' if key_takeaways_enabled else 'Disabled'}")
        log_message(f"🎥 YouTube Embed: {'Enabled' if embed_video_enabled else 'Disabled'}")
        
        # Calculate schedule intervals (more robust parsing + debug logs)
        schedule_intervals = []
        if post_status in ('schedule', 'future'):
            log_message(f"   🗓️ Schedule requested: date='{schedule_date}' time='{schedule_time}'")

            def try_parse(dt_str, fmt):
                try:
                    return datetime.strptime(dt_str, fmt)
                except Exception:
                    return None

            start_dt = None

            # Try common combined formats first
            combined = f"{schedule_date} {schedule_time}".strip()
            for fmt in ["%Y-%m-%d %H:%M", "%Y-%m-%d %I:%M %p", "%Y-%m-%d %I:%M%p", "%m/%d/%Y %H:%M", "%m/%d/%Y %I:%M %p", "%m/%d/%Y %I:%M%p", "%d/%m/%Y %H:%M", "%d/%m/%Y %I:%M %p", "%d/%m/%Y %I:%M%p"]:
                start_dt = try_parse(combined, fmt)
                if start_dt:
                    break

            # If combined failed, try parsing date and time separately
            if not start_dt and schedule_date:
                for date_fmt in ["%Y-%m-%d", "%m/%d/%Y", "%d-%m-%Y", "%d/%m/%Y"]:
                    date_part = try_parse(schedule_date, date_fmt)
                    if date_part:
                        # attach time
                        time_part = None
                        for time_fmt in ["%H:%M", "%I:%M %p", "%I:%M%p"]:
                            time_part = try_parse(schedule_time, time_fmt) if schedule_time else None
                            if time_part:
                                start_dt = datetime.combine(date_part.date(), time_part.time())
                                break
                        if start_dt:
                            break

            if not start_dt:
                log_message(f"   ❌ Invalid schedule format or empty date/time: '{schedule_date}' '{schedule_time}'")
                schedule_intervals = []
            else:
                # Calculate total posts and days needed
                total_posts = len(keywords)
                days_needed = (total_posts + posts_per_day - 1) // posts_per_day  # Ceiling division

                # Calculate hours available per day from start time to next day 00:00
                start_hour = start_dt.hour + start_dt.minute / 60.0
                hours_available_per_day = 24.0 - start_hour

                # Calculate interval between posts within each day
                if posts_per_day > 1:
                    hours_between_posts_per_day = hours_available_per_day / posts_per_day
                else:
                    hours_between_posts_per_day = 0

                log_message(f"📅 Scheduling {total_posts} posts: {posts_per_day} per day over {days_needed} days")
                log_message(f"   ⏰ Daily schedule: {posts_per_day} posts from {start_dt.strftime('%Y-%m-%d %H:%M')} with {hours_between_posts_per_day:.1f}h intervals")

                post_index = 0
                for day in range(days_needed):
                    day_start = start_dt + timedelta(days=day)

                    for post_in_day in range(posts_per_day):
                        if post_index >= total_posts:
                            break

                        # Calculate post time within the day
                        post_time = day_start + timedelta(hours=post_in_day * hours_between_posts_per_day)
                        schedule_intervals.append(post_time)
                        post_index += 1
        
        # Track used image URLs to avoid duplicates
        used_image_urls = set()
        
        # Process each keyword
        for idx, keyword_entry in enumerate(keywords):
            if not generation_state['is_generating']:
                break
            
            # Parse: Title, Keyword, Category
            parts = [x.strip() for x in keyword_entry.split(',')]
            
            if len(parts) >= 3:
                title_keyword = parts[0]
                image_search_keyword = parts[1]  # Use keyword for image search
                category = parts[2]
            elif len(parts) == 2:
                title_keyword = parts[0]
                image_search_keyword = parts[1]  # Use keyword for image search
                category = "Uncategorized"
            else:
                title_keyword = parts[0]
                image_search_keyword = parts[0]  # Use keyword for image search
                category = "Uncategorized"
            
            generation_state['current_article'] = idx + 1
            
            log_message(f"\n📝 Article {idx + 1}/{len(keywords)}")
            log_message(f"   Title Keyword: {title_keyword}")
            log_message(f"   Image Search: {image_search_keyword}")
            log_message(f"   Category: {category}")
            
            # Generate article
            log_message("   ⏳ Generating article with AI...")
            article_html = generate_howto_article(
                title_keyword, image_search_keyword, category, app_config, word_count,
                quick_tips_enabled, key_takeaways_enabled, embed_video_enabled, images_per_post,
                used_image_urls, log_message, generate_ai_content
            )
            
            if not article_html:
                log_message("   ❌ Article generation failed")
                continue
            
            # Post to WordPress
            if app_config.get('wp_sites') and len(app_config.get('wp_sites', [])) > 0:
                scheduled_time = schedule_intervals[idx] if schedule_intervals else None
                # Debug: log what we're about to send to post_to_wordpress
                log_message(f"   🔍 Posting article #{idx+1}: post_status='{post_status}', scheduled_time='{scheduled_time}'")
                post_url = post_to_wordpress(article_html, title_keyword, category, app_config, post_status, scheduled_time, log_message, delay_min, delay_max)
                if post_url:
                    log_message(f"   ✅ Posted: {post_url}")
                    
                    # Save to history
                    history = load_history()
                    history.insert(0, {
                        'keyword': title_keyword,
                        'category': category,
                        'url': post_url,
                        'date': scheduled_time.strftime("%Y-%m-%d %H:%M:%S") if scheduled_time else datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        'type': 'How To Article',
                        'status': 'publish' if post_status == 'publish' else ('schedule' if post_status in ('schedule', 'future') else 'draft')
                    })
                    save_history(history)
            
            # Update progress after completing the article
            generation_state['progress'] = int((idx + 1) / len(keywords) * 100)
            socketio.emit('progress', {
                'current': idx + 1,
                'total': len(keywords),
                'percent': generation_state['progress']
            })
            
            # Small delay between articles
            if idx < len(keywords) - 1:
                time.sleep(random.uniform(2, 4))
        
        log_message(f"\n✅ Generation complete! Processed {generation_state['current_article']}/{len(keywords)} articles")
        generation_state['is_generating'] = False
        
    except Exception as e:
        log_message(f"❌ Generation error: {str(e)}")
        generation_state['is_generating'] = False


def generate_howto_article(title_keyword, image_search_keyword, category, config, word_count, quick_tips_enabled, key_takeaways_enabled, 
                         embed_video_enabled, images_per_post, used_image_urls, log_message, generate_ai_content):
    """Generate complete how to article with images and content"""
    try:
        # Generate title
        title = generate_post_title(title_keyword, config, log_message, generate_ai_content)
        log_message(f"   📰 Title: {title}")
        
        # Generate meta description
        meta_description = generate_meta_description(title_keyword, title, config, log_message, generate_ai_content)
        
        # Generate quick summary
        log_message("   📝 Generating quick summary...")
        quick_summary = generate_quick_summary(title_keyword, title, config, log_message, generate_ai_content)
        
        # Generate key takeaways
        log_message("   🎯 Generating key takeaways...")
        key_takeaways = generate_key_takeaways(title_keyword, title, config, log_message, generate_ai_content)
        
        # Generate main content
        content = generate_post_content(title_keyword, title, category, word_count, config, log_message, generate_ai_content)
        
        # Generate Quick Q&A if enabled
        quick_qa = ""
        if quick_tips_enabled:
            log_message("   ❓ Generating Quick Q&A...")
            quick_qa = generate_quick_qa(title_keyword, title, config, log_message, generate_ai_content)
        
        # Generate FAQs
        log_message("   ❓ Generating FAQs...")
        faqs = generate_faqs(title_keyword, title, config, log_message, generate_ai_content)
        
        # Search YouTube video if enabled
        youtube_video = ""
        if embed_video_enabled:
            log_message("   🎥 Searching for YouTube video...")
            youtube_video = search_youtube_video(title_keyword, title, config, log_message)
        
        # Generate and add images using Bing (use image_search_keyword for searching)
        log_message(f"   🖼️ Generating {images_per_post} images...")
        content_with_images, featured_image_id = add_images_to_content(
            content, image_search_keyword, title, category, images_per_post, 
            used_image_urls, config, log_message
        )
        
        # Add anchors to headings
        content_with_images = add_anchors_to_headings(content_with_images)
        
        # Generate table of contents
        toc = generate_table_of_contents(content_with_images)
        
        # Assemble final content
        final_content = assemble_final_content(
            content_with_images, toc, quick_qa, youtube_video,
            quick_tips_enabled, embed_video_enabled, quick_summary, key_takeaways, key_takeaways_enabled
        )
        
        return {
            'title': title,
            'content': final_content,
            'meta_description': meta_description,
            'featured_image_id': featured_image_id,
            'category': category
        }
        
    except Exception as e:
        log_message(f"   ❌ Error generating article: {str(e)}")
        return None


def generate_post_title(keyword, config, log_message, generate_ai_content):
    """Generate SEO-optimized title"""
    try:
        # Check if keyword has '-' or ':' to preserve them
        has_dash = '-' in keyword
        has_colon = ':' in keyword
        
        # Get year settings
        year = config.get('year', '2025')
        include_year = config.get('include_year_in_title', False)
        
        prompt = f"""Generate an SEO-optimized blog post title for the keyword: "{keyword}"

Requirements:
- 50-60 characters
{f"- Include year {year} in the title" if include_year else ""}
- Include the keyword naturally
- Engaging and click-worthy
- No quotes or special formatting
{"- You can use '-' (dash) if needed" if has_dash else "- Do NOT use '-' (dash)"}
{"- You can use ':' (colon) if needed" if has_colon else "- Do NOT use ':' (colon)"}

Return only the title, nothing else."""
        
        # Readability snippet is injected by app.generate_ai_content centrally to avoid duplicates

        content, api_used = generate_ai_content(prompt, config)
        if content:
            title = content.strip().strip('"\'')
            
            # Clean title: remove unwanted special chars except allowed ones
            allowed_chars = set()
            if has_dash:
                allowed_chars.add('-')
            if has_colon:
                allowed_chars.add(':')
            
            # Remove all special chars except alphanumeric, spaces, and allowed ones
            cleaned_title = ''
            for char in title:
                if char.isalnum() or char.isspace():
                    cleaned_title += char
                elif char in allowed_chars:
                    cleaned_title += char
            
            # Clean up extra spaces
            title = ' '.join(cleaned_title.split())
            
            if len(title) > 90:
                title = title[:87] + "..."
            return title
        else:
            return keyword.title()
            
    except Exception as e:
        log_message(f"   ⚠️ Title generation error: {str(e)}")
        return keyword.title()


def generate_meta_description(keyword, title, config, log_message, generate_ai_content):
    """Generate SEO meta description"""
    try:
        prompt = f"""Generate an SEO-optimized meta description for:
Title: {title}
Keyword: {keyword}

Requirements:
- Exactly 150-160 characters
- Include keyword naturally
- Engaging and descriptive
- No quotes

Return only the description."""
        
        # Readability snippet is injected by app.generate_ai_content centrally to avoid duplicates
        content, api_used = generate_ai_content(prompt, config)
        if content:
            desc = content.strip().strip('"\'')
            if len(desc) > 160:
                desc = desc[:157] + "..."
            return desc
        else:
            return f"Comprehensive guide about {keyword}. Learn everything you need to know."
            
    except Exception as e:
        return f"Comprehensive guide about {keyword}. Learn everything you need to know."


def generate_quick_summary(keyword, title, config, log_message, generate_ai_content):
    """Generate a bolded quick summary"""
    try:
        prompt = f"""Write a concise, bolded summary paragraph for the article titled "{title}" about "{keyword}".

Requirements:
- 2-3 sentences maximum
- Start with the most important point
- Use <strong> tags for emphasis (not **bold**)
- Keep it under 150 words
- Make it engaging and informative

Return only the HTML paragraph with <strong> tags for emphasis."""
        
        content, api_used = generate_ai_content(prompt, config)
        if content:
            # Clean up any markdown formatting
            content = re.sub(r'\*\*([^\*]+)\*\*', r'<strong>\1</strong>', content)
            content = content.strip()
            try:
                if config.get('readability_local_simplify', False):
                    content = readability.local_simplify_html(content, config, log_message)
            except Exception as e:
                log_message(f"   ⚠️ Local simplify failed: {e}")
            return content
        else:
            return f"<p><strong>{keyword}</strong> is an essential topic that provides valuable insights and practical knowledge for anyone interested in learning more about this subject.</p>"
            
    except Exception as e:
        return f"<p><strong>{keyword}</strong> is an essential topic that provides valuable insights and practical knowledge.</p>"


def generate_key_takeaways(keyword, title, config, log_message, generate_ai_content):
    """Generate key takeaways section"""
    try:
        prompt = f"""Create a "Key Takeaways" section for the article "{title}" about "{keyword}".

Requirements:
- 5-7 bullet points
- Each point should be actionable or insightful
- Start with strong, clear statements
- Use <strong> tags for emphasis (not **bold**)
- Keep each point under 20 words
- Focus on the most important information

Format as HTML:
<h2>Key Takeaways</h2>
<ul>
<li><strong>Point 1:</strong> explanation</li>
<li><strong>Point 2:</strong> explanation</li>
...
</ul>

Return only the HTML."""
        
        content, api_used = generate_ai_content(prompt, config)
        if content:
            # Clean up any markdown formatting
            content = re.sub(r'\*\*([^\*]+)\*\*', r'<strong>\1</strong>', content)
            content = content.strip()
            try:
                if config.get('readability_local_simplify', False):
                    content = readability.local_simplify_html(content, config, log_message)
            except Exception as e:
                log_message(f"   ⚠️ Local simplify failed: {e}")
            return content
        else:
            return f"""<h2>Key Takeaways</h2>
<ul>
<li><strong>Understanding {keyword}:</strong> Provides essential knowledge for making informed decisions</li>
<li><strong>Practical applications:</strong> Can be applied in various real-world scenarios</li>
<li><strong>Key benefits:</strong> Offers significant advantages when properly implemented</li>
<li><strong>Important considerations:</strong> Requires attention to specific details and best practices</li>
<li><strong>Future implications:</strong> Continues to evolve and impact related fields</li>
</ul>"""
            
    except Exception as e:
        return f"""<h2>Key Takeaways</h2>
<ul>
<li><strong>Understanding {keyword}:</strong> Provides essential knowledge for making informed decisions</li>
<li><strong>Practical applications:</strong> Can be applied in various real-world scenarios</li>
</ul>"""


def generate_post_content(keyword, title, category, word_count, config, log_message, generate_ai_content):
    """Generate main article content"""
    try:
        prompt = f"""Write a detailed, SEO-optimized, human-style "How to [TASK]" article.

Requirements:
1. Follow a conversational, friendly, and easy-to-read tone (Grade 6–8 readability).
2. Provide step-by-step instructions with clear explanations.
3. Include:
   - SEO-friendly introduction that explains the problem.
   - A quick overview of what tools/materials are needed.
   - A step-by-step guide with numbered steps.
   - Pro tips, warnings, or common mistakes.
   - FAQs (5–7) with helpful answers.
   - A short conclusion with actionable advice.

SEO Requirements:
- Use the keyword **"[TARGET KEYWORD]"** naturally 1–2 times per section.
- Include related keywords and semantic phrases.
- Make content unique and avoid repetitive sentences.
- Optimize headings (H2, H3) using keyword variations.

Content Quality Rules:
- No fluff, no generic AI-sounding lines.
- Use examples, real-life scenarios, and practical insights.
- Keep paragraphs short (1–3 sentences).
- Make every step simple and doable.

Return the complete article in HTML format only, using proper HTML tags:
- Use <h2> for main section headings
- Use <h3> for step subheadings
- Use <p> for paragraphs
- Use <ul> and <li> for bullet points
- Use <strong> for emphasis (not **bold**)
- Use <blockquote> for tips and warnings
- Use <em> for italics

Article Structure:
H1: How to {title}
H2: Why This Matters / Understanding the Problem
H2: What You Need
H2: Step-by-Step Guide to {title}
H3: Step 1: …
H3: Step 2: …
H3: Step 3: … (continue as needed)
H2: Pro Tips & Common Mistakes to Avoid
H2: FAQs About {title}
H2: Final Thoughts

Target Keyword: "{title}"
Length: {word_count} words"""
        
        # Readability snippet is injected by app.generate_ai_content centrally to avoid duplicates
        content, api_used = generate_ai_content(prompt, config)
        if content:
            # Add image placeholder at the very beginning
            image_placeholder = "[FEATURED_IMAGE_PLACEHOLDER]"
            # Optionally run a local simplification pass to further improve readability without API calls
            try:
                if config.get('readability_local_simplify', False):
                    if config.get('readability_log_score', False):
                        try:
                            pre_score = readability.compute_flesch_reading_ease(content)
                            log_message(f"   📊 Readability before local simplify: {pre_score}")
                        except Exception:
                            pass
                    content = readability.local_simplify_html(content, config, log_message)
                    if config.get('readability_log_score', False):
                        try:
                            post_score = readability.compute_flesch_reading_ease(content)
                            log_message(f"   📊 Readability after local simplify: {post_score}")
                        except Exception:
                            pass
            except Exception as e:
                log_message(f"   ⚠️ Local simplify failed: {e}")
            return f"{image_placeholder}\n\n{content.strip()}"
        else:
            return f"[FEATURED_IMAGE_PLACEHOLDER]\n\n<p>This is a comprehensive guide about <strong>{keyword}</strong>.</p>"
            
    except Exception as e:
        log_message(f"   ⚠️ Content generation error: {str(e)}")
        return f"[FEATURED_IMAGE_PLACEHOLDER]\n\n<p>This is a comprehensive guide about <strong>{keyword}</strong>.</p>"


def generate_quick_qa(keyword, title, config, log_message, generate_ai_content):
    """Generate 5 quick questions and answers"""
    try:
        prompt = f"""Generate exactly 5 quick questions and answers about "{keyword}" for the blog post titled "{title}".

Requirements:
- Quick, common questions people have
- Answers should be 1-2 sentences, direct and helpful
- Conversational, engaging tone
- Include keyword naturally
- HTML format: <h3>Question?</h3><p>Answer...</p>

Return HTML only, no additional text."""
        
        content, api_used = generate_ai_content(prompt, config)
        if content:
            try:
                if config.get('readability_local_simplify', False):
                    content = readability.local_simplify_html(content, config, log_message)
            except Exception as e:
                log_message(f"   ⚠️ Local simplify failed: {e}")
            return content.strip()
        else:
            return f"""<h3>What is {keyword}?</h3>
<p><strong>{keyword}</strong> refers to essential knowledge and techniques that can significantly improve your understanding and results.</p>

<h3>Why is {keyword} important?</h3>
<p>Mastering <strong>{keyword}</strong> provides practical benefits and helps you achieve better outcomes.</p>

<h3>How does {keyword} work?</h3>
<p><strong>{keyword}</strong> involves specific methods and approaches that deliver effective results.</p>

<h3>When should I use {keyword}?</h3>
<p>You can apply <strong>{keyword}</strong> techniques whenever you need better results.</p>

<h3>What are the benefits of {keyword}?</h3>
<p>Learning <strong>{keyword}</strong> offers numerous advantages including improved efficiency and practical applications.</p>"""
            
    except Exception as e:
        return f"""<h3>What is {keyword}?</h3>
<p><strong>{keyword}</strong> refers to essential knowledge and techniques.</p>"""


def generate_faqs(keyword, title, config, log_message, generate_ai_content):
    """Generate SEO-optimized FAQs"""
    try:
        prompt = f"""Generate 6 FAQs for "{keyword}" (title: "{title}").

Requirements:
- Natural questions people ask
- Include keyword in some questions
- 2-3 sentence answers
- HTML format: <h3>Question?</h3><p>Answer...</p>

Return HTML only."""
        
        content, api_used = generate_ai_content(prompt, config)
        if content:
            try:
                if config.get('readability_local_simplify', False):
                    content = readability.local_simplify_html(content, config, log_message)
            except Exception as e:
                log_message(f"   ⚠️ Local simplify failed: {e}")
            return content.strip()
        else:
            return f"""<h3>What is {keyword}?</h3>
<p><strong>{keyword}</strong> is an important topic with many practical applications and benefits.</p>

<h3>How can {keyword} help me?</h3>
<p>Understanding <strong>{keyword}</strong> can improve your knowledge and provide practical solutions.</p>"""
            
    except Exception as e:
        return f"""<h3>What is {keyword}?</h3>
<p><strong>{keyword}</strong> is an important topic with many practical applications.</p>"""


def search_youtube_video(keyword, title, config, log_message):
    """Search YouTube for related videos"""
    try:
        youtube_api_key = config.get('youtube_api_key', '')
        if not youtube_api_key:
            log_message("   ⚠️ YouTube API key not configured")
            return ""
        
        from googleapiclient.discovery import build
        
        search_query = f"{title} {keyword}"
        youtube = build('youtube', 'v3', developerKey=youtube_api_key)
        
        search_response = youtube.search().list(
            q=search_query,
            part='snippet',
            type='video',
            maxResults=5,
            order='relevance',
            safeSearch='strict'
        ).execute()
        
        items = search_response.get('items', [])
        
        if items:
            video = items[0]
            video_id = video['id']['videoId']
            video_title = video['snippet']['title']
            channel_title = video['snippet']['channelTitle']
            description = video['snippet']['description'][:150] + '...' if len(video['snippet']['description']) > 150 else video['snippet']['description']
            
            log_message(f"   📺 Found video: {video_title}")
            
            embed_html = f'''
<div class="youtube-video-container" style="text-align: center; margin: 30px 0; padding: 20px; background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%); border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
    <h3 style="color: #2c3e50; margin-bottom: 15px; font-size: 1.4em;">🎥 Related Video: {video_title}</h3>
    <div style="position: relative; padding-bottom: 56.25%; height: 0; overflow: hidden; border-radius: 8px; box-shadow: 0 8px 25px rgba(0,0,0,0.15);">
        <iframe width="560" height="315" 
                src="https://www.youtube.com/embed/{video_id}?rel=0" 
                title="{video_title}" 
                frameborder="0" 
                allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" 
                allowfullscreen 
                style="position: absolute; top: 0; left: 0; width: 100%; height: 100%; border-radius: 8px;">
        </iframe>
    </div>
    <div style="margin-top: 15px; text-align: left; max-width: 560px; margin-left: auto; margin-right: auto;">
        <p style="margin: 8px 0; color: #34495e; font-weight: 600; font-size: 1em;">
            📺 <strong>{channel_title}</strong>
        </p>
        <p style="margin: 8px 0; color: #7f8c8d; font-size: 0.9em; line-height: 1.4;">
            {description}
        </p>
    </div>
</div>
'''
            return embed_html
        else:
            log_message("   ⚠️ No YouTube videos found")
            return ""
            
    except Exception as e:
        log_message(f"   ⚠️ YouTube search error: {str(e)}")
        return ""


def search_bing_image(keyword, title, used_urls, config, log_message):
    """Search and download image from Bing using bing-image-urls library"""
    try:
        log_message(f"      🔍 Searching Bing for image: '{keyword}'")

        # Use bing-image-urls library to get image URLs
        image_urls = bing_image_urls(keyword, limit=20)

        if not image_urls:
            log_message(f"      ❌ No images found for '{keyword}'")
            return None, None

        log_message(f"      📊 Found {len(image_urls)} image URLs")

        # Try to download images
        for idx, url in enumerate(image_urls):
            if url in used_urls:
                continue

            try:
                img_headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                    'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
                    'Referer': 'https://www.bing.com/'
                }

                img_response = requests.get(url, timeout=30, headers=img_headers, allow_redirects=True)

                if img_response.status_code == 200:
                    content_img = img_response.content

                    # Check if it's actually an image and large enough
                    if len(content_img) > 10000:  # At least 10KB
                        try:
                            img = Image.open(io.BytesIO(content_img))

                            # Check image dimensions
                            width, height = img.size
                            if width >= 300 and height >= 200:  # Minimum dimensions
                                # Convert to RGB if necessary
                                if img.mode in ('RGBA', 'LA', 'P'):
                                    img = img.convert('RGB')

                                # Save as WebP
                                webp_buffer = io.BytesIO()
                                img.save(webp_buffer, format='WebP', quality=85, optimize=True)
                                webp_content = webp_buffer.getvalue()

                                log_message(f"      ✅ Found image ({width}x{height}, {len(webp_content)} bytes)")
                                used_urls.add(url)

                                return webp_content, url
                            else:
                                log_message(f"      ⚠️ Image too small: {width}x{height}")
                        except Exception as img_error:
                            continue
            except Exception as download_error:
                continue

        log_message(f"      ❌ No valid images found after checking {len(image_urls)} URLs")
        return None, None

    except Exception as e:
        log_message(f"      ❌ Bing search error: {str(e)[:100]}")
        return None, None
def create_placeholder_image(keyword, title):
    """Create a professional placeholder image using PIL"""
    try:
        width, height = 1200, 630
        
        # Create gradient background
        img = Image.new('RGB', (width, height), color='#1e3a8a')
        draw = ImageDraw.Draw(img)
        
        # Try to load font
        try:
            font_title = ImageFont.truetype("arial.ttf", 48)
            font_keyword = ImageFont.truetype("arial.ttf", 32)
        except:
            font_title = font_keyword = ImageFont.load_default()
        
        # Draw title
        title_words = title.split()
        title_lines = []
        current_line = []
        
        for word in title_words:
            test_line = ' '.join(current_line + [word])
            if font_title:
                bbox = draw.textbbox((0, 0), test_line, font=font_title)
                if bbox[2] - bbox[0] < width - 120:
                    current_line.append(word)
                else:
                    if current_line:
                        title_lines.append(' '.join(current_line))
                        current_line = [word]
                    else:
                        title_lines.append(word)
        
        if current_line:
            title_lines.append(' '.join(current_line))
        
        # Calculate positions
        total_text_height = len(title_lines) * 60 + 100
        start_y = (height - total_text_height) // 2
        
        # Draw title lines
        for i, line in enumerate(title_lines):
            bbox = draw.textbbox((0, 0), line, font=font_title)
            text_width = bbox[2] - bbox[0]
            x = (width - text_width) // 2
            y = start_y + i * 60
            
            # Text shadow
            draw.text((x + 2, y + 2), line, fill='#000000', font=font_title)
            draw.text((x, y), line, fill='#ffffff', font=font_title)
        
        # Draw keyword
        keyword_text = f"📝 {keyword.title()}"
        bbox = draw.textbbox((0, 0), keyword_text, font=font_keyword)
        text_width = bbox[2] - bbox[0]
        x = (width - text_width) // 2
        y = start_y + len(title_lines) * 60 + 40
        
        padding = 20
        draw.rectangle([x - padding, y - 10, x + text_width + padding, y + 40], 
                     fill='#3b82f6', outline='#ffffff', width=2)
        draw.text((x, y), keyword_text, fill='#ffffff', font=font_keyword)
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='WebP', quality=85, optimize=True)
        
        return img_byte_arr.getvalue()
        
    except Exception as e:
        # Return simple solid color image
        simple_img = Image.new('RGB', (1200, 630), color='#1e3a8a')
        img_byte_arr = io.BytesIO()
        simple_img.save(img_byte_arr, format='WebP', quality=85, optimize=True)
        return img_byte_arr.getvalue()


def add_text_overlay_to_image(image_data, title, keyword):
    """Add text overlay to image"""
    try:
        img = Image.open(io.BytesIO(image_data))
        
        # Resize to standard size
        target_width, target_height = 1200, 630
        
        img_ratio = img.width / img.height
        target_ratio = target_width / target_height
        
        if img_ratio > target_ratio:
            new_height = target_height
            new_width = int(new_height * img_ratio)
        else:
            new_width = target_width
            new_height = int(new_width / img_ratio)
        
        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # Crop to center
        left = (new_width - target_width) // 2
        top = (new_height - target_height) // 2
        img = img.crop((left, top, left + target_width, top + target_height))
        
        # Create overlay
        draw = ImageDraw.Draw(img)
        
        try:
            font_title = ImageFont.truetype("arial.ttf", 48)
            font_subtitle = ImageFont.truetype("arial.ttf", 28)
        except:
            font_title = font_subtitle = ImageFont.load_default()
        
        # Wrap text
        title_lines = wrap_text(title, font_title, draw, target_width - 100)
        
        # Calculate overlay position
        total_text_height = len(title_lines) * 60 + 40
        overlay_y = target_height - total_text_height - 40
        
        # Create semi-transparent overlay
        overlay = Image.new('RGBA', (target_width, target_height), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        overlay_draw.rectangle([0, overlay_y, target_width, target_height], fill=(0, 0, 0, 180))
        
        # Blend overlay
        img = img.convert('RGBA')
        img = Image.alpha_composite(img, overlay)
        img = img.convert('RGB')
        
        draw = ImageDraw.Draw(img)
        
        # Draw title
        y_position = overlay_y + 20
        for line in title_lines:
            bbox = draw.textbbox((0, 0), line, font=font_title)
            text_width = bbox[2] - bbox[0]
            x = (target_width - text_width) // 2
            
            draw.text((x + 2, y_position + 2), line, fill=(0, 0, 0, 255), font=font_title)
            draw.text((x, y_position), line, fill=(255, 255, 255, 255), font=font_title)
            y_position += 60
        
        # Add keyword
        keyword_text = f"📝 {keyword.title()}"
        bbox = draw.textbbox((0, 0), keyword_text, font=font_subtitle)
        text_width = bbox[2] - bbox[0]
        x = (target_width - text_width) // 2
        
        padding = 15
        draw.rectangle([x - padding, y_position - 5, x + text_width + padding, y_position + 35], 
                     fill=(59, 130, 246, 200))
        
        draw.text((x + 1, y_position + 1), keyword_text, fill=(0, 0, 0, 255), font=font_subtitle)
        draw.text((x, y_position), keyword_text, fill=(255, 255, 255, 255), font=font_subtitle)
        
        # Convert to bytes
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format='WebP', quality=85, optimize=True)
        
        return img_byte_arr.getvalue()
        
    except Exception as e:
        return image_data


def wrap_text(text, font, draw, max_width):
    """Wrap text to fit within max_width"""
    words = text.split()
    lines = []
    current_line = []
    
    for word in words:
        test_line = ' '.join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        if bbox[2] - bbox[0] <= max_width:
            current_line.append(word)
        else:
            if current_line:
                lines.append(' '.join(current_line))
                current_line = [word]
            else:
                lines.append(word)
    
    if current_line:
        lines.append(' '.join(current_line))
    
    return lines


def add_images_to_content(content, keyword, title, category, images_per_post, used_image_urls, config, log_message):
    """Add Bing images with text overlay to content"""
    try:
        featured_image_id = None
        
        # For how-to articles, make image search more specific by adding "how to" if not present
        search_keyword = keyword
        if not keyword.lower().startswith('how to'):
            search_keyword = f"how to {keyword}"
        
        # Generate images (max 4)
        num_images = min(images_per_post, 4)
        
        for i in range(num_images):
            # Search for image
            image_data, source_url = search_bing_image(search_keyword, title, used_image_urls, config, log_message)
            
            if image_data:
                # Add text overlay
                overlayed_image = add_text_overlay_to_image(image_data, title, category)
                
                # Upload to WordPress
                image_id = upload_image_to_wordpress(overlayed_image, search_keyword, title, i, config, log_message)
                
                if image_id:
                    if i == 0:
                        featured_image_id = image_id
                    
                    # Get image URL
                    image_url = get_image_url(image_id, config)
                    
                    if image_url:
                        # Create image HTML
                        image_credit = ""
                        if source_url:
                            try:
                                from urllib.parse import urlparse
                                parsed_url = urlparse(source_url)
                                domain = parsed_url.netloc
                                if domain.startswith('www.'):
                                    domain = domain[4:]
                                image_credit = f'<p style="font-size: 0.75em; color: #888; margin-top: 8px; text-align: center;">Image source: {domain}</p>'
                            except:
                                pass
                        
                        if i == 0:
                            # Featured image at the beginning
                            image_html = f'''<div style="text-align: center; margin: 15px 0 20px 0;">
<img src="{image_url}" alt="{title}" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);" />
<p style="font-style: italic; color: #666; margin-top: 8px; font-size: 0.9em;">Featured image for {search_keyword}</p>
{image_credit}
</div>'''
                            content = content.replace("[FEATURED_IMAGE_PLACEHOLDER]", image_html)
                        else:
                            # Content images
                            image_html = f'''
<div style="text-align: center; margin: 30px 0; padding: 20px; background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%); border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.1);">
    <img src="{image_url}" alt="{title}" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);" />
    <p style="font-style: italic; color: #666; margin-top: 12px; font-size: 0.9em;">Visual guide about {search_keyword}</p>
    {image_credit}
</div>'''
                            # Insert into content at strategic positions
                            content = insert_content_image(content, image_html, i - 1)
            else:
                # Use placeholder for featured image
                if i == 0:
                    placeholder_data = create_placeholder_image(search_keyword, title)
                    image_id = upload_image_to_wordpress(placeholder_data, search_keyword, title, i, config, log_message)
                    if image_id:
                        featured_image_id = image_id
                        image_url = get_image_url(image_id, config)
                        if image_url:
                            image_html = f'''<div style="text-align: center; margin: 15px 0 20px 0;">
<img src="{image_url}" alt="{title}" style="max-width: 100%; height: auto; border-radius: 8px; box-shadow: 0 4px 8px rgba(0,0,0,0.1);" />
<p style="font-style: italic; color: #666; margin-top: 8px; font-size: 0.9em;">Featured image for {keyword}</p>
</div>'''
                            content = content.replace("[FEATURED_IMAGE_PLACEHOLDER]", image_html)
        
        # Remove placeholder if still present
        content = content.replace("[FEATURED_IMAGE_PLACEHOLDER]", "")
        
        return content, featured_image_id
        
    except Exception as e:
        log_message(f"   ⚠️ Image processing error: {str(e)}")
        content = content.replace("[FEATURED_IMAGE_PLACEHOLDER]", "")
        return content, None


def insert_content_image(content, image_html, image_index):
    """Insert image at strategic position"""
    try:
        h2_matches = list(re.finditer(r'<h2[^>]*>.*?</h2>', content, re.IGNORECASE | re.DOTALL))
        
        if len(h2_matches) > image_index + 1:
            target_h2_end = h2_matches[image_index + 1].end()
            
            remaining_content = content[target_h2_end:]
            paragraphs = remaining_content.split('</p>')
            
            if len(paragraphs) >= 2:
                insert_pos = target_h2_end + len(paragraphs[0]) + 4
                content = content[:insert_pos] + f"\n{image_html}\n" + content[insert_pos:]
            else:
                content = content[:target_h2_end] + f"\n{image_html}\n" + content[target_h2_end:]
        
        return content
        
    except Exception as e:
        return content


def upload_image_to_wordpress(image_data, keyword, title, index, config, log_message):
    """Upload image to WordPress"""
    try:
        # Get selected WordPress site config
        def get_wp_config(config):
            wp_sites = config.get('wp_sites', [])
            selected_index = config.get('selected_wp_site', 0)
            
            if wp_sites and 0 <= selected_index < len(wp_sites):
                return wp_sites[selected_index]
            elif wp_sites:
                return wp_sites[0]  # Fallback to first site
            else:
                return {'name': 'Default Site', 'url': '', 'user': '', 'app_password': ''}
        
        wp_config = get_wp_config(config)
        wp_url = wp_config.get('url', '').rstrip('/')
        wp_user = wp_config.get('user', '')
        wp_password = wp_config.get('app_password', '').replace(' ', '')
        
        if not wp_url or not wp_user or not wp_password:
            return None
        
        wp_api_base = f"{wp_url}/wp-json/wp/v2"
        
        safe_filename = re.sub(r'[^a-zA-Z0-9\s-]', '', keyword.lower())
        safe_filename = re.sub(r'\s+', '-', safe_filename)
        filename = f"{safe_filename}-{index}.webp"
        
        credentials = f"{wp_user}:{wp_password}"
        token = base64.b64encode(credentials.encode()).decode()
        auth_header = f"Basic {token}"
        
        headers = {'Authorization': auth_header}
        files = {'file': (filename, image_data, 'image/webp')}
        
        data = {
            'alt_text': f"{title}",
            'caption': f"Image for {keyword}",
            'description': f"Visual content for {keyword}"
        }
        
        response = requests.post(f"{wp_api_base}/media", headers=headers, files=files, data=data, timeout=30)
        
        if response.status_code == 201:
            media_data = response.json()
            log_message(f"      ✅ Image uploaded (ID: {media_data['id']})")
            return media_data['id']
        else:
            log_message(f"      ⚠️ Image upload failed: {response.status_code}")
            return None
            
    except Exception as e:
        log_message(f"      ⚠️ Image upload error: {str(e)}")
        return None


def get_image_url(image_id, config):
    """Get image URL from WordPress"""
    try:
        # Get selected WordPress site config
        def get_wp_config(config):
            wp_sites = config.get('wp_sites', [])
            selected_index = config.get('selected_wp_site', 0)
            
            if wp_sites and 0 <= selected_index < len(wp_sites):
                return wp_sites[selected_index]
            elif wp_sites:
                return wp_sites[0]  # Fallback to first site
            else:
                return {'name': 'Default Site', 'url': '', 'user': '', 'app_password': ''}
        
        wp_config = get_wp_config(config)
        wp_url = wp_config.get('url', '').rstrip('/')
        wp_user = wp_config.get('user', '')
        wp_password = wp_config.get('app_password', '').replace(' ', '')
        
        wp_api_base = f"{wp_url}/wp-json/wp/v2"

        # Build auth header for this request
        credentials = f"{wp_user}:{wp_password}"
        token = base64.b64encode(credentials.encode()).decode()
        auth_header = f"Basic {token}"
        headers = {'Authorization': auth_header}

        response = requests.get(f"{wp_api_base}/media/{image_id}", headers=headers, timeout=10)
        
        if response.status_code == 200:
            media_data = response.json()
            return media_data.get('source_url', '')
        else:
            return None
            
    except Exception as e:
        return None


def add_anchors_to_headings(content):
    """Add anchor IDs to headings for table of contents"""
    try:
        def replace_heading(match):
            tag = match.group(1)
            heading_text = match.group(2)
            anchor_id = re.sub(r'[^a-z0-9]+', '-', heading_text.lower()).strip('-')
            return f'<{tag} id="{anchor_id}">{heading_text}</{tag}>'
        
        content = re.sub(r'<(h[23])(?:\s[^>]*)?>([^<]+)</h[23]>', replace_heading, flags=re.IGNORECASE)
        return content
        
    except Exception as e:
        return content


def generate_table_of_contents(content):
    """Generate table of contents from H2 headings"""
    try:
        h2_matches = re.findall(r'<h2[^>]*id="([^"]+)"[^>]*>([^<]+)</h2>', content, re.IGNORECASE)
        
        if len(h2_matches) < 2:
            return ""
        
        toc_items = []
        for anchor_id, heading_text in h2_matches:
            toc_items.append(f'<li><a href="#{anchor_id}" style="color: #3b82f6; text-decoration: none; hover: text-decoration: underline;">{heading_text}</a></li>')
        
        toc_html = f'''
<div style="background: #f0f9ff; padding: 25px; border-radius: 12px; margin: 25px 0; border-left: 4px solid #3b82f6; box-shadow: 0 2px 8px rgba(59,130,246,0.1);">
    <h2 style="color: #1e40af; margin-top: 0; margin-bottom: 15px; font-size: 1.5em; display: flex; align-items: center;">
        📑 Table of Contents
    </h2>
    <ul style="list-style: none; padding-left: 0; margin: 0;">
        {''.join(toc_items)}
    </ul>
</div>
'''
        return toc_html
        
    except Exception as e:
        return ""


def assemble_final_content(content, toc, quick_qa, youtube_video, quick_qa_enabled, embed_video_enabled, quick_summary, key_takeaways, key_takeaways_enabled):
    """Assemble all content parts into final HTML"""
    try:
        # Extract image from content start
        image_part = ""
        content_without_image = content
        
        if content.startswith('<div style="text-align: center'):
            div_end = content.find('</div>') + 6
            image_part = content[:div_end]
            content_without_image = content[div_end:].strip()
        
        # Find intro and main content
        if '<h2' in content_without_image:
            intro_part = content_without_image[:content_without_image.find('<h2')].strip()
            main_content = content_without_image[content_without_image.find('<h2'):].strip()
        else:
            intro_part = content_without_image
            main_content = ""
        
        # Build final content
        parts = [image_part]
        
        # Add quick summary right after the image
        if quick_summary:
            parts.append(quick_summary)
        
        if intro_part:
            parts.append(intro_part)
        
        # Add key takeaways before other content
        if key_takeaways_enabled and key_takeaways:
            parts.append(key_takeaways)
        
        if quick_qa_enabled and quick_qa:
            parts.append("<h2>Quick Answers to Common Questions</h2>")
            parts.append(quick_qa)
        
        if toc:
            parts.append(toc)
        
        if main_content:
            # Check if we need to insert YouTube video before Final Thoughts
            if embed_video_enabled and youtube_video:
                # Look for "Final Thoughts" section
                final_thoughts_pattern = r'(<h2[^>]*>Final Thoughts</h2>)'
                match = re.search(final_thoughts_pattern, main_content, re.IGNORECASE)
                if match:
                    # Split content at Final Thoughts
                    insert_pos = match.start()
                    content_before = main_content[:insert_pos]
                    content_after = main_content[insert_pos:]
                    # Insert YouTube video before Final Thoughts
                    parts.append(content_before)
                    parts.append(youtube_video)
                    parts.append(content_after)
                else:
                    # If no Final Thoughts found, append normally
                    parts.append(main_content)
                    parts.append(youtube_video)
            else:
                parts.append(main_content)
        
        # Remove the duplicate FAQ addition since FAQs are already in main_content
        # if faqs:
        #     parts.append("<h2>Frequently Asked Questions</h2>")
        #     parts.append(faqs)
        
        return "\n\n".join(parts)
        
    except Exception as e:
        return content


def generate_post_tags(keyword, category, article_data):
    """Generate 2-3 relevant tags for how-to article"""
    try:
        tags = []
        
        # Add category as first tag
        if category and category.strip():
            tags.append(category.strip())
        
        # Add keyword as second tag
        if keyword and keyword.strip():
            tags.append(keyword.strip())
        
        # Extract keywords from article title and content
        title = article_data.get('title', '').lower()
        content = article_data.get('content', '').lower()
        
        # Common keywords to extract for how-to articles
        howto_keywords = [
            'how-to', 'tutorial', 'guide', 'step-by-step', 'instructions', 'tips',
            'beginner', 'easy', 'simple', 'quick', 'fast', 'complete', 'ultimate',
            'diy', 'make', 'create', 'build', 'learn', 'master', 'improve'
        ]
        
        for keyword in howto_keywords:
            if keyword in title or keyword in content:
                if keyword not in [tag.lower() for tag in tags]:
                    tags.append(keyword.title())
                    if len(tags) >= 3:
                        break
        
        # If we don't have enough tags, add generic how-to terms
        if len(tags) < 3:
            howto_terms = ['Tutorial', 'Guide', 'How-To', 'Tips']
            for term in howto_terms:
                if term not in tags and len(tags) < 3:
                    tags.append(term)
        
        # Ensure we have at least 2 tags
        while len(tags) < 2:
            tags.append('Guide')
        
        return tags[:3]  # Return max 3 tags
        
    except Exception as e:
        # Fallback tags
        return ['Guide', 'Tutorial']


def post_to_wordpress(article_data, keyword, category, config, post_status, scheduled_time, log_message, delay_min=1.5, delay_max=3.0):
    """Post article to WordPress"""
    try:
        import base64
        
        # Get selected WordPress site config
        def get_wp_config(config):
            wp_sites = config.get('wp_sites', [])
            selected_index = config.get('selected_wp_site', 0)
            
            if wp_sites and 0 <= selected_index < len(wp_sites):
                return wp_sites[selected_index]
            elif wp_sites:
                return wp_sites[0]  # Fallback to first site
            else:
                return {'name': 'Default Site', 'url': '', 'user': '', 'app_password': ''}
        
        wp_config = get_wp_config(config)
        wp_url = wp_config.get('url', '').rstrip('/')
        wp_user = wp_config.get('user', '')
        wp_password = wp_config.get('app_password', '').replace(' ', '')
        
        if not wp_url or not wp_user or not wp_password:
            log_message("   ⚠️ WordPress credentials not configured")
            return None
        
        wp_api_base = f"{wp_url}/wp-json/wp/v2"
        
        credentials = f"{wp_user}:{wp_password}"
        token = base64.b64encode(credentials.encode()).decode()
        auth_header = f"Basic {token}"
        
        # Get or create category
        category_id = get_or_create_category(category, config, log_message)
        
        # Generate and get/create tags
        tag_names = generate_post_tags(keyword, category, article_data)
        tag_ids = []
        for tag_name in tag_names:
            tag_id = get_or_create_tag(tag_name, config, log_message)
            if tag_id:
                tag_ids.append(tag_id)
        
        # Add delay before WordPress API calls
        time.sleep(random.uniform(delay_min, delay_max))
        
        # Prepare post data
        post_data = {
            'title': article_data['title'],
            'content': article_data['content'],
            'categories': [category_id],
            'tags': tag_ids,
            'excerpt': article_data['meta_description'],
            'slug': re.sub(r'[^a-z0-9]+', '-', keyword.lower()).strip('-'),
            'meta': {
                'description': article_data['meta_description']
            }
        }
        
        if article_data['featured_image_id']:
            post_data['featured_media'] = article_data['featured_image_id']
        
        # Set status and date
        # Accept both 'schedule' and WordPress-style 'future' as scheduling requests
        if post_status in ('schedule', 'future'):
            if scheduled_time:
                if scheduled_time <= datetime.now():
                    scheduled_time = datetime.now() + timedelta(minutes=5)
                post_data['status'] = 'future'
                post_data['date'] = scheduled_time.strftime('%Y-%m-%dT%H:%M:%S')
            else:
                # Scheduling was requested but parsing failed; schedule for ~5 minutes from now
                fallback_time = datetime.now() + timedelta(minutes=5)
                post_data['status'] = 'future'
                post_data['date'] = fallback_time.strftime('%Y-%m-%dT%H:%M:%S')
                log_message(f"   ℹ️ Scheduling fallback used: {post_data['date']} (scheduled_time was missing)")
        else:
            post_data['status'] = 'publish' if post_status == 'publish' else 'draft'

        # Debug: show the post payload status/date being sent (no creds)
        try:
            debug_status = post_data.get('status')
            debug_date = post_data.get('date', '')
            log_message(f"   📨 Sending to WordPress: status='{debug_status}', date='{debug_date}'")
        except Exception:
            pass

        # Post to WordPress using HTTPBasicAuth (consistent with other modules)
        response = requests.post(
            f"{wp_api_base}/posts",
            json=post_data,
            auth=HTTPBasicAuth(wp_user, wp_password),
            timeout=60
        )

        if response.status_code in [200, 201]:
            post_response = response.json()
            return post_response.get('link', '')
        else:
            log_message(f"   ❌ Post creation failed: {response.status_code} - {response.text[:200]}")
            return None
            
    except Exception as e:
        log_message(f"   ❌ Post creation error: {str(e)}")
        return None


def get_or_create_category(category_name, config, log_message):
    """Get existing category ID or create new category"""
    try:
        import base64
        
        # Get selected WordPress site config
        def get_wp_config(config):
            wp_sites = config.get('wp_sites', [])
            selected_index = config.get('selected_wp_site', 0)
            
            if wp_sites and 0 <= selected_index < len(wp_sites):
                return wp_sites[selected_index]
            elif wp_sites:
                return wp_sites[0]  # Fallback to first site
            else:
                return {'name': 'Default Site', 'url': '', 'user': '', 'app_password': ''}
        
        wp_config = get_wp_config(config)
        wp_url = wp_config.get('url', '').rstrip('/')
        wp_user = wp_config.get('user', '')
        wp_password = wp_config.get('app_password', '').replace(' ', '')
        
        wp_api_base = f"{wp_url}/wp-json/wp/v2"
        
        credentials = f"{wp_user}:{wp_password}"
        token = base64.b64encode(credentials.encode()).decode()
        auth_header = f"Basic {token}"
        
        headers = {
            'Authorization': auth_header,
            'Content-Type': 'application/json'
        }
        
        # Check if category exists
        response = requests.get(f"{wp_api_base}/categories", headers=headers, params={'search': category_name}, timeout=10)
        
        if response.status_code == 200:
            categories = response.json()
            for cat in categories:
                if cat['name'].lower() == category_name.lower():
                    return cat['id']
        
        # Create new category
        data = {
            'name': category_name,
            'slug': re.sub(r'[^a-z0-9]+', '-', category_name.lower()).strip('-')
        }
        
        response = requests.post(f"{wp_api_base}/categories", headers=headers, json=data, timeout=10)
        
        if response.status_code == 201:
            category_data = response.json()
            return category_data['id']
        else:
            return 1  # Default to Uncategorized
            
    except Exception as e:
        return 1  # Default to Uncategorized


def get_or_create_tag(tag_name, config, log_message):
    """Get existing tag ID or create new tag"""
    try:
        import base64
        
        # Get selected WordPress site config
        def get_wp_config(config):
            wp_sites = config.get('wp_sites', [])
            selected_index = config.get('selected_wp_site', 0)
            
            if wp_sites and 0 <= selected_index < len(wp_sites):
                return wp_sites[selected_index]
            elif wp_sites:
                return wp_sites[0]  # Fallback to first site
            else:
                return {'name': 'Default Site', 'url': '', 'user': '', 'app_password': ''}
        
        wp_config = get_wp_config(config)
        wp_url = wp_config.get('url', '').rstrip('/')
        wp_user = wp_config.get('user', '')
        wp_password = wp_config.get('app_password', '').replace(' ', '')
        
        wp_api_base = f"{wp_url}/wp-json/wp/v2"
        
        credentials = f"{wp_user}:{wp_password}"
        token = base64.b64encode(credentials.encode()).decode()
        auth_header = f"Basic {token}"
        
        headers = {
            'Authorization': auth_header,
            'Content-Type': 'application/json'
        }
        
        # Check if tag exists
        response = requests.get(f"{wp_api_base}/tags", headers=headers, params={'search': tag_name}, timeout=10)
        
        if response.status_code == 200:
            tags = response.json()
            for tag in tags:
                if tag['name'].lower() == tag_name.lower():
                    return tag['id']
        
        # Create new tag
        data = {
            'name': tag_name,
            'slug': re.sub(r'[^a-z0-9]+', '-', tag_name.lower()).strip('-')
        }
        
        response = requests.post(f"{wp_api_base}/tags", headers=headers, json=data, timeout=10)
        
        if response.status_code == 201:
            tag_data = response.json()
            log_message(f"      🏷️ Created tag: {tag_name} (ID: {tag_data['id']})")
            return tag_data['id']
        else:
            log_message(f"      ⚠️ Failed to create tag: {tag_name}")
            return None
            
    except Exception as e:
        log_message(f"      ⚠️ Tag error: {str(e)}")
        return None