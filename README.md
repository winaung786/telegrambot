# AI News Telegram Bot 🤖

A Python-based Telegram bot that automatically sends you messages when new blog posts or announcements are published by major AI companies.

## 📰 Tracked Sources

This bot monitors the following AI news sources:

1. **Google AI Blog** → https://ai.googleblog.com/feeds/posts/default (RSS)
2. **OpenAI Blog** → https://openai.com/blog (Web scraping)
3. **Meta AI Blog** → https://ai.facebook.com/blog (Web scraping)
4. **NVIDIA AI Blog** → https://blogs.nvidia.com/blog/category/ai/feed/ (RSS)
5. **Microsoft AI Blog** → https://blogs.microsoft.com/ai/feed/ (RSS)

## 🚀 Features

- ✅ **RSS Feed Parsing** for blogs with RSS feeds
- ✅ **Web Scraping** for blogs without RSS feeds
- ✅ **Duplicate Prevention** - stores processed posts to avoid spam
- ✅ **Automatic Scheduling** - checks for updates every 30 minutes (configurable)
- ✅ **Telegram Integration** - sends formatted messages with post links
- ✅ **Optional AI Summarization** - uses Gemini Pro API to summarize content
- ✅ **Robust Error Handling** - continues running even if individual sources fail
- ✅ **Logging** - comprehensive logging for monitoring and debugging

## 📋 Requirements

- Python 3.8 or higher
- Telegram Bot Token (from @BotFather)
- Your Telegram Chat ID
- Optional: Gemini API Key for content summarization

## 🔧 Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/winaung786/telegrambot.git
   cd telegrambot
   ```

2. **Install required packages:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```
   
   Edit the `.env` file with your configuration:
   ```env
   # Required
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
   TELEGRAM_CHAT_ID=your_chat_id_here
   
   # Optional
   GEMINI_API_KEY=your_gemini_api_key_here
   CHECK_INTERVAL_MINUTES=30
   ENABLE_SUMMARIZATION=false
   ```

## 🔑 Getting Your Credentials

### Telegram Bot Token
1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow the instructions to create your bot
4. Copy the bot token provided

### Telegram Chat ID
1. Start a chat with your newly created bot
2. Send any message to the bot
3. Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
4. Look for the `"chat":{"id":` value in the response

### Gemini API Key (Optional)
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Create a new API key
4. Copy the key to your `.env` file

## 🏃‍♂️ Running the Bot

### Continuous Mode (Recommended)
Run the bot continuously with automatic scheduling:
```bash
python ai_news_bot.py
```

The bot will:
- Check for new posts every 30 minutes (or your configured interval)
- Send notifications for new AI blog posts
- Run indefinitely until stopped with Ctrl+C

### Test Mode
Run a single check to test your setup:
```bash
python ai_news_bot.py --test
```

## 📁 Project Structure

```
telegrambot/
├── ai_news_bot.py          # Main bot script
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
├── .env                   # Your environment variables (create this)
├── processed_posts.json   # Tracks processed posts (auto-created)
├── ai_news_bot.log        # Bot log file (auto-created)
└── README.md              # This file
```

## ⚙️ Configuration Options

Edit your `.env` file to customize the bot behavior:

| Variable | Default | Description |
|----------|---------|-------------|
| `TELEGRAM_BOT_TOKEN` | Required | Your Telegram bot token |
| `TELEGRAM_CHAT_ID` | Required | Your Telegram chat ID |
| `GEMINI_API_KEY` | Optional | Gemini API key for summarization |
| `CHECK_INTERVAL_MINUTES` | 30 | How often to check for new posts |
| `ENABLE_SUMMARIZATION` | false | Enable AI summarization of posts |

## 🔄 How It Works

1. **Initialization**: Bot loads configuration and connects to Telegram
2. **Source Monitoring**: 
   - RSS feeds are parsed using `feedparser`
   - Non-RSS blogs are scraped using `requests` + `BeautifulSoup`
3. **Duplicate Prevention**: Post URLs are stored in `processed_posts.json`
4. **Content Processing**: 
   - New posts are formatted for Telegram
   - Optional: Content is summarized using Gemini API
5. **Notification**: Formatted messages are sent to your Telegram chat
6. **Scheduling**: Process repeats every 30 minutes (configurable)

## 📝 Sample Output

When a new AI blog post is found, you'll receive a message like this:

```
🤖 Google AI Blog

📰 Introducing Gemini 2.0: Our new AI model

📝 AI Summary:
Google has announced Gemini 2.0, a significant upgrade to their AI model with improved reasoning capabilities and multimodal understanding. The new model shows enhanced performance across various benchmarks and introduces novel features for developers.

🔗 Read more
📅 Published: 2024-01-15T10:30:00Z
```

## 🛠️ Troubleshooting

### Common Issues

1. **Bot not receiving messages**: Check your bot token and chat ID
2. **Web scraping failures**: Some sites may block automated requests
3. **Rate limiting**: The bot includes delays between messages to prevent this
4. **Missing dependencies**: Run `pip install -r requirements.txt`

### Logs

Check `ai_news_bot.log` for detailed error messages and bot activity.

### Testing

Run the bot in test mode to verify your setup:
```bash
python ai_news_bot.py --test
```

## 🤝 Contributing

Feel free to submit issues and pull requests to improve the bot!

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This bot is for educational and personal use. Be respectful of the websites you're scraping and follow their robots.txt guidelines. Some sites may require additional measures to access their content programmatically.