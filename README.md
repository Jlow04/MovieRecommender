# AI-Powered Movie Recommender 🎬🤖

A secure, intelligent movie recommendation system powered by GitHub Models AI and real-time TMDB data.

## ✨ Features

* **🤖 AI-Powered Recommendations** - Uses GitHub Models (gpt-4o-mini) for intelligent, personalized movie suggestions
* **🔥 Real-time Movie Data** - Fetches latest movie information from TMDB API with professional date formatting
* **�️ Production-Grade Security** - Input sanitization, injection prevention, and robust error handling
* **🎭 Optional Genre Filtering** - Choose genres to refine your recommendations
* **😊 Mood-Based Selection** - Set your current mood for better-matched suggestions
* **📅 Professional Date Display** - User-friendly date formatting (e.g., "July 30, 2014")
* **� Robust Parsing** - Multiple fallback strategies for handling AI responses
* **🖼️ Clean UI** - Streamlined interface focused on AI recommendations

---

## 🚀 Installation

1. **Clone or download** this project to your local machine
2. **Install Python 3.8+** if you haven't already
3. **Install dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

---

## 🔑 API Setup

### TMDB API Key (Required)
1. Go to [TMDB](https://themoviedb.org) and create a free account
2. Navigate to Settings → API
3. Request an API key (it's free!)
4. Copy your API key

### GitHub Token (Required for AI recommendations)
1. Go to [GitHub](https://github.com) and ensure you have access to GitHub Models
2. Generate a Personal Access Token with appropriate permissions
3. Copy your GitHub token

**Note:** GitHub Models provides free AI inference for many use cases

---

## 🎯 How to Run

1. **Start the application:**
   ```bash
   streamlit run mobi.py
   ```

2. **Open your browser** to the URL shown (usually `http://localhost:8501`)

3. **Configure APIs:**
   - Enter your TMDB API key in the sidebar
   - Enter your GitHub token for AI recommendations

4. **Start exploring:**
   - Describe what kind of movie you want
   - Optionally set genre preferences and mood
   - Get AI-powered recommendations!

---

## 🎮 How to Use

### 🤖 AI Recommendations
1. **Describe your preferences:** "I want a sci-fi thriller with good ratings" or "Something funny for a relaxing evening"
2. **Optional filters:** Choose genres and mood to refine results
3. **Get recommendations:** Click "Get AI Recommendations" for personalized suggestions
4. **Browse results:** View movies with ratings, release dates, and detailed descriptions

### � Movie Information
- **Professional display:** Properly formatted release dates (e.g., "July 30, 2014")
- **Comprehensive details:** Ratings, genres, cast, and plot summaries
- **Real-time data:** Always up-to-date information from TMDB

---

## 🧠 How It Works

### AI Intelligence
- **GitHub Models Integration:** Uses gpt-4o-mini for natural language understanding
- **Secure Processing:** Input sanitization and injection attack prevention
- **Robust Parsing:** Multiple fallback strategies for handling AI responses
- **Error Resilience:** Graceful degradation when AI services are unavailable

### Real-time Data
- **TMDB Integration:** Fetches current movie data, ratings, and metadata
- **Professional Formatting:** Converts raw dates to user-friendly format
- **Comprehensive Search:** Advanced fuzzy matching for accurate movie identification
- **Quality Filtering:** Ensures high-quality recommendations

### Security Features
- **Input Validation:** Length limits and character escaping
- **Injection Prevention:** Protects against prompt injection attacks
- **Rate Limiting:** Prevents API abuse and ensures service stability
- **Error Handling:** Comprehensive exception management

---

## 🛠️ Configuration

### API Keys
- **TMDB:** Free, required for all movie data
- **GitHub Token:** Free with GitHub account, required for AI recommendations

### Customization
- **Genre Filtering:** Optional genre selection from TMDB categories
- **Mood Settings:** Choose from predefined mood categories for better matching
- **Input Validation:** Automatic sanitization and length validation
- **Response Parsing:** Multiple fallback strategies for AI response handling

---

## 📁 Project Structure

```
MovieRecommender/
├── mobi.py              # Main application
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

**No CSV files needed!** All data comes from live APIs.

---

## 🔧 Technical Features

- **Production-Grade Security:** Input sanitization, injection prevention, comprehensive validation
- **Robust Error Handling:** Multiple fallback strategies and graceful degradation
- **GitHub Models Integration:** Modern AI API with efficient token usage
- **TMDB API Client:** Professional movie data fetching with fuzzy matching
- **Clean Architecture:** Streamlined codebase focused on core functionality
- **Professional UI:** User-friendly interface with proper date formatting
- **Performance Optimized:** Efficient API calls and response processing

---

## 🚨 Troubleshooting

### "API request failed"
- Check your TMDB API key is correct
- Ensure you have internet connection
- Verify TMDB service is accessible

### "AI recommendation failed"
- Check your GitHub token is correct and has proper permissions
- Ensure GitHub Models service is accessible
- Try a simpler description if the request seems complex
- Check for any input validation errors

### "Invalid movie format"
- The AI response parsing has multiple fallback strategies
- Try rephrasing your request for better AI understanding
- Check that the description is clear and specific

---

## 💡 Tips for Best Results

1. **Be Descriptive:** Clear descriptions help the AI understand your preferences better
2. **Use Natural Language:** Describe movies like you would to a friend
3. **Try Different Approaches:** Experiment with mood settings and genre filters
4. **Be Patient:** Complex requests may take a moment to process
5. **Check Your APIs:** Ensure both TMDB and GitHub tokens are valid

---

## 🆕 What's New in Current Version

- ✅ **Security First:** Production-grade input sanitization and injection prevention
- ✅ **GitHub Models:** Modern AI integration replacing OpenAI dependency
- ✅ **Professional Dates:** User-friendly date formatting (e.g., "July 30, 2014")
- ✅ **Robust Parsing:** Multiple fallback strategies for AI response handling
- ✅ **Clean Interface:** Streamlined UI focused on core AI recommendations
- ✅ **Enhanced Error Handling:** Comprehensive validation and graceful degradation
- ❌ **Removed:** Complex rating systems, trending features, discovery modes
- ❌ **Removed:** User preference tracking and learning systems

---

© 2025 AI Movie Recommender Project
**Powered by TMDB API & GitHub Models**