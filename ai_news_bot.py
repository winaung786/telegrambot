#!/usr/bin/env python3
"""
AI News Telegram Bot

A Python-based Telegram bot that automatically sends messages when new blog posts
or announcements are published by major AI companies.

Tracked sources:
- Google AI Blog (RSS)
- OpenAI Blog (Web scraping)
- Meta AI Blog (Web scraping)
- NVIDIA AI Blog (RSS)
- Microsoft AI Blog (RSS)
"""

import os
import json
import time
import logging
import schedule
import feedparser
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
from dotenv import load_dotenv
import telegram
from telegram.error import TelegramError

# Optional Gemini API integration
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ai_news_bot.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class AINewsBot:
    def __init__(self):
        """Initialize the AI News Bot with configuration from environment variables."""
        self.bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.chat_id = os.getenv('TELEGRAM_CHAT_ID')
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.enable_summarization = os.getenv('ENABLE_SUMMARIZATION', 'false').lower() == 'true'
        self.check_interval = int(os.getenv('CHECK_INTERVAL_MINUTES', '30'))
        
        # Storage file for tracking processed posts
        self.storage_file = 'processed_posts.json'
        
        # Initialize Telegram bot
        if not self.bot_token or not self.chat_id:
            raise ValueError("TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID must be set in environment variables")
        
        self.bot = telegram.Bot(token=self.bot_token)
        
        # Initialize Gemini if available and enabled
        self.gemini_model = None
        if GEMINI_AVAILABLE and self.enable_summarization and self.gemini_api_key:
            try:
                genai.configure(api_key=self.gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-pro')
                logger.info("Gemini API initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini API: {e}")
        
        # News sources configuration
        self.news_sources = {
            'google_ai': {
                'name': 'Google AI Blog',
                'url': 'https://ai.googleblog.com/feeds/posts/default',
                'type': 'rss'
            },
            'openai': {
                'name': 'OpenAI Blog',
                'url': 'https://openai.com/blog',
                'type': 'scrape'
            },
            'meta_ai': {
                'name': 'Meta AI Blog',
                'url': 'https://ai.facebook.com/blog',
                'type': 'scrape'
            },
            'nvidia_ai': {
                'name': 'NVIDIA AI Blog',
                'url': 'https://blogs.nvidia.com/blog/category/ai/feed/',
                'type': 'rss'
            },
            'microsoft_ai': {
                'name': 'Microsoft AI Blog',
                'url': 'https://blogs.microsoft.com/ai/feed/',
                'type': 'rss'
            }
        }
        
        # Load processed posts
        self.processed_posts = self.load_processed_posts()
        
        logger.info("AI News Bot initialized successfully")

    def load_processed_posts(self) -> Dict:
        """Load previously processed posts from storage file."""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"Error loading processed posts: {e}")
        return {}

    def save_processed_posts(self):
        """Save processed posts to storage file."""
        try:
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(self.processed_posts, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Error saving processed posts: {e}")

    def fetch_rss_feed(self, url: str) -> List[Dict]:
        """Fetch and parse RSS feed."""
        try:
            feed = feedparser.parse(url)
            posts = []
            
            for entry in feed.entries[:5]:  # Get latest 5 posts
                post = {
                    'title': entry.title,
                    'link': entry.link,
                    'published': getattr(entry, 'published', ''),
                    'summary': getattr(entry, 'summary', '')
                }
                posts.append(post)
            
            return posts
        except Exception as e:
            logger.error(f"Error fetching RSS feed {url}: {e}")
            return []

    def scrape_openai_blog(self) -> List[Dict]:
        """Scrape OpenAI blog for latest posts."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get('https://openai.com/blog', headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            posts = []
            
            # Look for blog post links (this selector may need adjustment based on OpenAI's current structure)
            article_links = soup.find_all('a', href=True)
            blog_links = [link for link in article_links if '/blog/' in link.get('href', '')]
            
            for link in blog_links[:5]:  # Get latest 5 posts
                href = link.get('href')
                if href.startswith('/'):
                    href = 'https://openai.com' + href
                
                title = link.get_text(strip=True)
                if title and len(title) > 10:  # Filter out short/empty titles
                    post = {
                        'title': title,
                        'link': href,
                        'published': '',
                        'summary': ''
                    }
                    posts.append(post)
            
            return posts[:5]  # Return top 5 unique posts
        except Exception as e:
            logger.error(f"Error scraping OpenAI blog: {e}")
            return []

    def scrape_meta_ai_blog(self) -> List[Dict]:
        """Scrape Meta AI blog for latest posts."""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get('https://ai.facebook.com/blog', headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            posts = []
            
            # Look for blog post titles and links
            article_elements = soup.find_all(['article', 'div'], class_=lambda x: x and ('post' in x.lower() or 'article' in x.lower()))
            
            for element in article_elements[:5]:
                title_elem = element.find(['h1', 'h2', 'h3', 'a'])
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    link_elem = title_elem if title_elem.name == 'a' else title_elem.find('a')
                    
                    if link_elem and title and len(title) > 10:
                        href = link_elem.get('href', '')
                        if href.startswith('/'):
                            href = 'https://ai.facebook.com' + href
                        
                        post = {
                            'title': title,
                            'link': href,
                            'published': '',
                            'summary': ''
                        }
                        posts.append(post)
            
            return posts[:5]
        except Exception as e:
            logger.error(f"Error scraping Meta AI blog: {e}")
            return []

    def get_news_from_source(self, source_key: str, source_config: Dict) -> List[Dict]:
        """Get news from a specific source."""
        if source_config['type'] == 'rss':
            return self.fetch_rss_feed(source_config['url'])
        elif source_config['type'] == 'scrape':
            if source_key == 'openai':
                return self.scrape_openai_blog()
            elif source_key == 'meta_ai':
                return self.scrape_meta_ai_blog()
        return []

    def is_new_post(self, source_key: str, post: Dict) -> bool:
        """Check if a post is new (not previously processed)."""
        if source_key not in self.processed_posts:
            self.processed_posts[source_key] = []
        
        post_id = post['link']
        return post_id not in self.processed_posts[source_key]

    def mark_post_as_processed(self, source_key: str, post: Dict):
        """Mark a post as processed."""
        if source_key not in self.processed_posts:
            self.processed_posts[source_key] = []
        
        post_id = post['link']
        self.processed_posts[source_key].append(post_id)
        
        # Keep only the last 100 processed posts per source to prevent file from growing too large
        if len(self.processed_posts[source_key]) > 100:
            self.processed_posts[source_key] = self.processed_posts[source_key][-100:]

    def summarize_content(self, title: str, summary: str) -> Optional[str]:
        """Summarize content using Gemini API if available."""
        if not self.gemini_model:
            return None
        
        try:
            content = f"Title: {title}\n\nSummary: {summary}" if summary else f"Title: {title}"
            prompt = f"Please provide a brief 2-3 sentence summary of this AI/ML blog post:\n\n{content}"
            
            response = self.gemini_model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return None

    def format_message(self, source_name: str, post: Dict) -> str:
        """Format a message for Telegram."""
        message = f"🤖 **{source_name}**\n\n"
        message += f"📰 **{post['title']}**\n\n"
        
        if post.get('summary') and self.enable_summarization:
            ai_summary = self.summarize_content(post['title'], post['summary'])
            if ai_summary:
                message += f"📝 **AI Summary:**\n{ai_summary}\n\n"
        
        message += f"🔗 [Read more]({post['link']})"
        
        if post.get('published'):
            message += f"\n📅 Published: {post['published']}"
        
        return message

    def send_telegram_message(self, message: str):
        """Send a message to Telegram."""
        try:
            self.bot.send_message(
                chat_id=self.chat_id,
                text=message,
                parse_mode='Markdown',
                disable_web_page_preview=False
            )
            logger.info("Message sent successfully to Telegram")
        except TelegramError as e:
            logger.error(f"Error sending Telegram message: {e}")
        except Exception as e:
            logger.error(f"Unexpected error sending message: {e}")

    def check_for_news(self):
        """Check all news sources for new posts."""
        logger.info("Checking for new AI news...")
        
        new_posts_found = 0
        
        for source_key, source_config in self.news_sources.items():
            try:
                logger.info(f"Checking {source_config['name']}...")
                posts = self.get_news_from_source(source_key, source_config)
                
                for post in posts:
                    if self.is_new_post(source_key, post):
                        logger.info(f"New post found: {post['title']}")
                        
                        # Format and send message
                        message = self.format_message(source_config['name'], post)
                        self.send_telegram_message(message)
                        
                        # Mark as processed
                        self.mark_post_as_processed(source_key, post)
                        new_posts_found += 1
                        
                        # Add small delay between messages to avoid rate limiting
                        time.sleep(2)
                
            except Exception as e:
                logger.error(f"Error checking {source_config['name']}: {e}")
        
        if new_posts_found == 0:
            logger.info("No new posts found")
        else:
            logger.info(f"Found and sent {new_posts_found} new posts")
        
        # Save processed posts after each check
        self.save_processed_posts()

    def run_continuous(self):
        """Run the bot continuously with scheduled checks."""
        logger.info(f"Starting AI News Bot - checking every {self.check_interval} minutes")
        
        # Schedule the job
        schedule.every(self.check_interval).minutes.do(self.check_for_news)
        
        # Run initial check
        self.check_for_news()
        
        # Keep the bot running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute for scheduled jobs

    def run_once(self):
        """Run a single check for testing purposes."""
        logger.info("Running single check for new AI news...")
        self.check_for_news()

def main():
    """Main function to run the bot."""
    try:
        bot = AINewsBot()
        
        # Check if running in test mode
        if len(os.sys.argv) > 1 and os.sys.argv[1] == '--test':
            bot.run_once()
        else:
            bot.run_continuous()
            
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        raise

if __name__ == "__main__":
    main()