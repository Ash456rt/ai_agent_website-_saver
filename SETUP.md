# AI Link Agent Setup Guide

## 🚀 Quick Start

1. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

2. **Set up OpenAI API Key:**

   **Option A: Environment Variable (Recommended)**

   ```bash
   # Windows
   set OPENAI_API_KEY=your_api_key_here

   # Mac/Linux
   export OPENAI_API_KEY=your_api_key_here
   ```

   **Option B: Streamlit Secrets**
   Create `.streamlit/secrets.toml` file:

   ```toml
   OPENAI_API_KEY = "your_api_key_here"
   ```

3. **Run the application:**
   ```bash
   streamlit run app.py
   ```

## 🤖 AI Chat Commands

The AI agent understands natural language commands:

- **Save websites:** "Save YouTube for videos", "Add GitHub for coding"
- **Find websites:** "Find my code websites", "Show me video sites"
- **Delete websites:** "Delete YouTube", "Remove GitHub"
- **List all:** "Show all my bookmarks", "List everything"

## 🔑 Getting OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key and set it as an environment variable

## 📝 Features

- **AI Chat Interface:** Natural language commands
- **Manual Entry:** Traditional form-based entry
- **URL Validation:** Ensures valid URLs are saved
- **Search & Filter:** Find websites by keywords
- **Delete Functionality:** Remove unwanted bookmarks
- **Persistent Storage:** Data saved in JSON format

## 🛠️ Troubleshooting

- **"OpenAI API key not found"**: Make sure you've set the API key correctly
- **"Error processing command"**: Check your internet connection and API key validity
- **App won't start**: Ensure all dependencies are installed with `pip install -r requirements.txt`
