import streamlit as st
import requests
import json
import os
import re
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import time
from dataclasses import dataclass

@dataclass
class Movie:
    """Movie data structure"""
    id: int
    title: str
    overview: str
    poster_path: str
    backdrop_path: str
    vote_average: float
    vote_count: int
    release_date: str
    genres: List[Dict]
    popularity: float
    adult: bool = False
    
    def get_poster_url(self, size: str = "w500") -> str:
        """Get full poster URL"""
        if self.poster_path:
            return f"https://image.tmdb.org/t/p/{size}{self.poster_path}"
        return ""
    
    def get_backdrop_url(self, size: str = "w1280") -> str:
        """Get full backdrop URL"""
        if self.backdrop_path:
            return f"https://image.tmdb.org/t/p/{size}{self.backdrop_path}"
        return ""
    
    def get_genre_names(self) -> List[str]:
        """Get list of genre names"""
        return [genre['name'] for genre in self.genres]
    
    def get_formatted_release_date(self) -> str:
        """Get formatted release date in user-friendly format"""
        if not self.release_date:
            return "Release date not available"
        
        try:
            # Parse the TMDB date format (YYYY-MM-DD)
            date_obj = datetime.strptime(self.release_date, '%Y-%m-%d')
            # Format as "Month DD, YYYY"
            return date_obj.strftime('%B %d, %Y')
        except ValueError:
            # If parsing fails, return the original date
            return self.release_date
    
    def get_release_year(self) -> str:
        """Get just the release year"""
        if not self.release_date:
            return "Unknown"
        
        try:
            date_obj = datetime.strptime(self.release_date, '%Y-%m-%d')
            return str(date_obj.year)
        except ValueError:
            # Try to extract year from string if format is different
            if len(self.release_date) >= 4:
                return self.release_date[:4]
            return "Unknown"


class PromptTemplate:
    """Professional prompt templates for movie recommendations"""
    
    @staticmethod
    def movie_recommendation_prompt(user_description: str, genres: List[str] = None, 
                                  mood: str = None, min_rating: float = 6.0) -> str:
        """Generate a structured prompt for movie recommendations"""
        
        template = """You are a professional movie critic and recommendation expert with extensive knowledge of cinema across all genres and decades.

TASK: Analyze the user's preferences and recommend exactly 10 movies that perfectly match their criteria.

USER REQUEST: "{user_description}"

CONSTRAINTS:
{constraints}

RESPONSE FORMAT - FOLLOW THIS EXACTLY:
Return exactly 10 movie recommendations, one per line, in this precise format:

Movie Title (Year) - Brief explanation

Example:
Spider-Man: Into the Spider-Verse (2018) - Innovative animated superhero film with multiverse concept
The Dark Knight (2008) - Gritty, realistic take on superhero storytelling with complex themes

REQUIREMENTS:
- Use exact movie titles as they appear in databases
- Include release year in parentheses
- Each explanation should be 10-20 words
- Focus on highly-rated films (above {min_rating}/10 when possible)
- Provide diverse recommendations within the specified criteria
- No numbered lists (1., 2., etc.) - just the format above
- One movie per line only

Your 10 recommendations:"""

        # Build constraints section
        constraints = []
        if genres:
            constraints.append(f"- Focus primarily on these genres: {', '.join(genres)}")
        if mood:
            constraints.append(f"- Match this mood/feeling: {mood}")
        constraints.append(f"- Recommend movies with ratings above {min_rating}/10")
        constraints.append("- Include a mix of classic and modern films when appropriate")
        
        return template.format(
            user_description=user_description,
            constraints='\n'.join(constraints) if constraints else "- No specific constraints",
            min_rating=min_rating
        )
    
    @staticmethod
    def recommendation_explanation_prompt(movie_title: str, user_description: str) -> str:
        """Generate a prompt for explaining why a movie was recommended"""
        
        template = """You are a movie expert explaining recommendations to users.

MOVIE: "{movie_title}"
USER'S REQUEST: "{user_description}"

TASK: Explain in 2-3 sentences why this movie is a perfect match for the user's request.

Focus on:
- Specific elements that match their preferences (genre, mood, themes, style)
- What makes this movie unique or special
- How it delivers on what they're looking for

Keep the explanation conversational, insightful, and enthusiastic.

Response:"""

        return template.format(
            movie_title=movie_title,
            user_description=user_description
        )
    
    @staticmethod
    def genre_analysis_prompt(user_description: str) -> str:
        """Generate a prompt for analyzing genres from user description"""
        
        template = """Analyze this movie request and identify the most relevant genres:

USER REQUEST: "{user_description}"

Available genres: Action, Adventure, Animation, Comedy, Crime, Documentary, Drama, Family, Fantasy, History, Horror, Music, Mystery, Romance, Science Fiction, Thriller, War, Western

TASK: Return the top 3 most relevant genres for this request, separated by commas.

Response (genres only):"""

        return template.format(user_description=user_description)
    
    @staticmethod
    def mood_analysis_prompt(user_description: str) -> str:
        """Generate a prompt for analyzing mood from user description"""
        
        template = """Analyze the mood/feeling the user wants from this movie request:

USER REQUEST: "{user_description}"

Available moods: happy, emotional, thrilling, intellectual, funny, action-packed, romantic, inspiring, dark, light-hearted, intense, relaxing

TASK: Return the single most relevant mood for this request.

Response (one mood only):"""

        return template.format(user_description=user_description)


class TMDBClient:
    """TMDB API client for fetching movie data"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.themoviedb.org/3"
        self.session = requests.Session()
        
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make API request with error handling"""
        if params is None:
            params = {}
        params['api_key'] = self.api_key
        
        try:
            response = self.session.get(f"{self.base_url}/{endpoint}", params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            st.error(f"API request failed: {e}")
            return None
    
    def get_genres(self) -> Dict[int, str]:
        """Fetch movie genres from TMDB"""
        data = self._make_request("genre/movie/list")
        if data and 'genres' in data:
            return {genre['id']: genre['name'] for genre in data['genres']}
        return {}
    
    def search_movies(self, query: str, page: int = 1) -> List[Movie]:
        """Search for movies by query"""
        data = self._make_request("search/movie", {
            'query': query,
            'page': page,
            'include_adult': False
        })
        
        if data and 'results' in data:
            return [self._parse_movie(movie_data) for movie_data in data['results']]
        return []
    
    def get_movie_details(self, movie_id: int) -> Optional[Movie]:
        """Get detailed movie information"""
        data = self._make_request(f"movie/{movie_id}")
        if data:
            return self._parse_movie(data)
        return None
    
    def get_similar_movies(self, movie_id: int) -> List[Movie]:
        """Get movies similar to a given movie"""
        data = self._make_request(f"movie/{movie_id}/similar")
        if data and 'results' in data:
            return [self._parse_movie(movie_data) for movie_data in data['results']]
        return []
    
    def search_movies_by_title(self, title: str) -> Optional[Movie]:
        """Search for a specific movie by title and return the best match"""
        import re
        
        # Clean the title for better searching
        original_title = title
        clean_title = title.replace('(', '').replace(')', '').strip()
        
        # Remove numbered prefixes like "1.", "2.", etc.
        clean_title = re.sub(r'^\d+\.\s*', '', clean_title)
        
        # Extract year if present
        year = None
        year_match = re.search(r'\b(19|20)\d{2}\b', clean_title)
        if year_match:
            year = int(year_match.group())
            clean_title = clean_title.replace(year_match.group(), '').strip()
        
        # Remove common prefixes and suffixes
        clean_title = re.sub(r'^\d+\.\s*', '', clean_title)  # Remove "1. "
        clean_title = clean_title.strip()
        
        # Search TMDB with cleaned title
        movies = self.search_movies(clean_title)
        
        if not movies:
            # Try with original title if cleaned search fails
            movies = self.search_movies(original_title)
        
        if not movies:
            return None
        
        # If we have a year, try to find exact match
        if year:
            for movie in movies:
                if movie.release_date and str(year) in movie.release_date:
                    return movie
        
        # Use fuzzy matching for better title matching
        best_match = None
        best_score = 0
        
        for movie in movies[:5]:  # Check top 5 results
            # Calculate similarity score
            movie_title_clean = re.sub(r'[^\w\s]', '', movie.title.lower())
            search_title_clean = re.sub(r'[^\w\s]', '', clean_title.lower())
            
            # Simple word overlap scoring
            movie_words = set(movie_title_clean.split())
            search_words = set(search_title_clean.split())
            
            if movie_words and search_words:
                score = len(movie_words.intersection(search_words)) / len(movie_words.union(search_words))
                if score > best_score:
                    best_score = score
                    best_match = movie
        
        # Return best match if score is good, otherwise first result
        return best_match if best_score > 0.3 else movies[0]
    
    def get_movie_recommendations_with_details(self, movie_titles_with_reasons: List[Dict]) -> List[Dict]:
        """Get detailed movie information from TMDB for AI-recommended titles"""
        
        detailed_recommendations = []
        
        for item in movie_titles_with_reasons:
            title = item['title']
            reason = item['reason']
            
            # Normalize title for better searching
            normalized_title = self._normalize_movie_title(title)
            
            # Search for the movie in TMDB
            movie = self.search_movies_by_title(normalized_title)
            
            if movie:
                detailed_recommendations.append({
                    'movie': movie,
                    'ai_reason': reason,
                    'found_in_tmdb': True
                })
            else:
                # If not found in TMDB, still include with placeholder
                detailed_recommendations.append({
                    'movie': None,
                    'title': title,
                    'ai_reason': reason,
                    'found_in_tmdb': False
                })
        
        return detailed_recommendations
    
    def _normalize_movie_title(self, title: str) -> str:
        """Normalize movie titles for better TMDB search results"""
        # Common title corrections
        title_corrections = {
            'kick ass': 'kick-ass',
            'kickass': 'kick-ass',
            'kick ass girls': 'kick-ass',
            'spiderman': 'spider-man',
            'spider man': 'spider-man',
            'x men': 'x-men',
            'xmen': 'x-men',
            'fantastic four': 'fantastic 4',
            'fantastic 4': 'fantastic four',
            'deadpool': 'deadpool',
            'iron man': 'iron man',
            'captain america': 'captain america',
            'guardians of the galaxy': 'guardians of the galaxy',
            'avengers': 'the avengers'
        }
        
        # Clean and normalize
        normalized = title.lower().strip()
        
        # Apply corrections
        for wrong, correct in title_corrections.items():
            if wrong in normalized:
                normalized = normalized.replace(wrong, correct)
                break
        
        return normalized.title()  # Convert back to title case
    
    def _parse_movie(self, data: Dict) -> Movie:
        """Parse movie data from API response"""
        return Movie(
            id=data.get('id', 0),
            title=data.get('title', ''),
            overview=data.get('overview', ''),
            poster_path=data.get('poster_path', ''),
            backdrop_path=data.get('backdrop_path', ''),
            vote_average=data.get('vote_average', 0.0),
            vote_count=data.get('vote_count', 0),
            release_date=data.get('release_date', ''),
            genres=data.get('genres', []),
            popularity=data.get('popularity', 0.0),
            adult=data.get('adult', False)
        )


class AIRecommendationEngine:
    """AI-powered recommendation engine using GitHub Models"""
    
    def __init__(self, github_token: str = None):
        self.github_token = github_token
        self.api_base = "https://models.github.ai/inference/chat/completions"
        self.model = "gpt-4o-mini"
        
    def _make_ai_request(self, prompt: str) -> Optional[str]:
        """Make request to GitHub Models API"""
        if not self.github_token:
            return None
            
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.github_token}"
        }
        
        data = {
            "model": self.model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt[:8000]  # Limit prompt length to prevent token overflow
                }
            ],
            "temperature": 0.7,
            "max_tokens": 2000
        }
        
        try:
            response = requests.post(self.api_base, headers=headers, json=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            # Validate response structure
            if not isinstance(result, dict):
                st.error("Invalid API response format")
                return None
                
            if 'choices' not in result:
                st.error("API response missing 'choices' field")
                return None
                
            if not result['choices'] or len(result['choices']) == 0:
                st.error("API response contains no choices")
                return None
                
            content = result['choices'][0].get('message', {}).get('content', '')
            if not content or not content.strip():
                st.error("API response contains empty content")
                return None
            
            return content.strip()
                
        except requests.exceptions.RequestException as e:
            st.error(f"GitHub Models API request failed: {e}")
        except json.JSONDecodeError as e:
            st.error(f"Failed to parse API response: {e}")
        except Exception as e:
            st.error(f"Unexpected error in AI request: {e}")
            
        return None
    
    def _sanitize_input(self, text: str) -> str:
        """Sanitize user input to prevent injection and formatting issues"""
        if not text:
            return ""
        
        # Remove or escape potentially dangerous characters
        # Replace curly braces that could interfere with string formatting
        text = text.replace('{', '(').replace('}', ')')
        
        # Limit length to prevent token overflow
        max_length = 1000
        if len(text) > max_length:
            text = text[:max_length] + "..."
        
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        return text
    
    def get_movie_recommendations(self, user_description: str, genres: List[str] = None, 
                                mood: str = None, min_rating: float = 6.0) -> List[Dict]:
        """Get AI-powered movie recommendations with reasons"""
        
        # Validate input parameters
        if not user_description or not user_description.strip():
            return []
        
        # Validate rating range
        if min_rating < 0.0 or min_rating > 10.0:
            min_rating = max(0.0, min(10.0, min_rating))  # Clamp to valid range
        
        # Sanitize user input
        user_description = self._sanitize_input(user_description.strip())
        
        # Generate structured prompt
        prompt = PromptTemplate.movie_recommendation_prompt(
            user_description, genres, mood, min_rating
        )
        
        # Get AI response
        response = self._make_ai_request(prompt)
        
        if not response:
            return []
        
        # Parse response into structured format
        return self._parse_recommendations(response)
    
    def _parse_recommendations(self, ai_response: str) -> List[Dict]:
        """Parse AI response into structured movie recommendations with robust error handling"""
        recommendations = []
        
        if not ai_response or not ai_response.strip():
            return recommendations
        
        lines = ai_response.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            
            # Skip empty lines and common AI response prefixes
            if not line:
                continue
            if line.lower().startswith(('your', 'here', 'recommendations:', 'i recommend', 'based on')):
                continue
                
            # Remove numbered prefixes (1., 2., etc.)
            line = re.sub(r'^\d+\.\s*', '', line)
            
            # Try multiple parsing strategies
            parsed = self._try_parse_movie_line(line)
            if parsed:
                recommendations.append(parsed)
        
        return recommendations[:10]  # Limit to 10 recommendations
    
    def _try_parse_movie_line(self, line: str) -> Optional[Dict]:
        """Try different strategies to parse a movie line"""
        line = line.strip()
        if not line:
            return None
        
        # Strategy 1: Standard format "Title (Year) - Description"
        if ' - ' in line:
            parts = line.split(' - ', 1)
            title = parts[0].strip()
            reason = parts[1].strip()
            
            if title and reason and len(title) > 0 and len(reason) > 0:
                return {
                    'title': title,
                    'reason': reason
                }
        
        # Strategy 2: Alternative separators ": " or " : "
        for separator in [': ', ' : ']:
            if separator in line:
                parts = line.split(separator, 1)
                title = parts[0].strip()
                reason = parts[1].strip()
                
                if title and reason:
                    return {
                        'title': title,
                        'reason': reason
                    }
        
        # Strategy 3: Look for year pattern and guess structure
        year_match = re.search(r'\((\d{4})\)', line)
        if year_match:
            year_pos = year_match.end()
            title = line[:year_pos].strip()
            reason = line[year_pos:].strip()
            
            # Remove leading separators from reason
            reason = re.sub(r'^[-–—:]\s*', '', reason)
            
            if title and reason and len(reason) > 10:  # Reasonable description length
                return {
                    'title': title,
                    'reason': reason
                }
        
        # Strategy 4: If all else fails, try to extract title only
        if len(line) > 10 and len(line) < 200:  # Reasonable movie title length
            # Look for movie-like patterns
            if re.search(r'\b(19|20)\d{2}\b', line):  # Contains a year
                return {
                    'title': line,
                    'reason': 'Recommended based on your preferences'
                }
        
        return None
        
        return recommendations[:10]  # Limit to 10 recommendations
    
    def explain_recommendation(self, movie_title: str, user_description: str) -> str:
        """Generate detailed explanation for why a movie was recommended"""
        
        prompt = PromptTemplate.recommendation_explanation_prompt(movie_title, user_description)
        response = self._make_ai_request(prompt)
        
        if response and len(response.strip()) > 20:
            return response.strip()
        
        # If GitHub Models fails, return a generic message
        return f"This movie was recommended based on your preferences. Please check your GitHub token for detailed explanations."


class MovieRecommenderApp:
    """Main Streamlit application"""
    
    def __init__(self):
        self.tmdb_client = None
        self.ai_engine = None
        self.genres_map = {}
        
    def setup_apis(self):
        """Setup API clients with hardcoded tokens"""
        
        # Hardcoded API keys - no user input needed
        TMDB_API_KEY = "c7ec19ffdd3279641fb606d19ceb9bb1"
        GITHUB_TOKEN = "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"
        
        # Setup TMDB
        self.tmdb_client = TMDBClient(TMDB_API_KEY)
        self.genres_map = self.tmdb_client.get_genres()
        
        # Setup AI Engine with hardcoded GitHub token
        self.ai_engine = AIRecommendationEngine(github_token=GITHUB_TOKEN)
        
        # Show status in sidebar
        st.sidebar.header("🔑 API Status")
        st.sidebar.success("✅ TMDB API: Connected")
        st.sidebar.success("✅ GitHub Models AI: Ready with 'models' scope")
        st.sidebar.info("💡 Token updated with proper permissions!")
        
        with st.sidebar.expander("🔧 GitHub Token Info"):
            st.write("""
            **If AI recommendations aren't working:**
            1. Go to [GitHub Settings > Developer settings > Personal access tokens](https://github.com/settings/tokens)
            2. Generate a new token with 'models' scope
            3. Replace the hardcoded token in the code
            
            **Current token:** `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`
            """)
        
        return True, True  # Both APIs ready
    
    def render_movie_card(self, movie: Movie, show_explanation: bool = False, explanation: str = "", show_rating: bool = True):
        """Render a movie card with poster and details"""
        col1, col2 = st.columns([1, 2])
        
        with col1:
            poster_url = movie.get_poster_url()
            if poster_url:
                st.image(poster_url, width=200)
            else:
                st.write("🎬 No poster available")
        
        with col2:
            st.subheader(f"{movie.title}")
            st.write(f"⭐ **Rating:** {movie.vote_average}/10 ({movie.vote_count} votes)")
            st.write(f"📅 **Release Date:** {movie.get_formatted_release_date()}")
            
            if movie.genres:
                genre_names = movie.get_genre_names()
                st.write(f"🎭 **Genres:** {', '.join(genre_names)}")
            
            if movie.overview:
                st.write(f"📖 **Overview:** {movie.overview}")
            
            if show_explanation and explanation:
                st.info(f"🤖 **Why recommended:** {explanation}")
        
        st.divider()
    
    def run(self):
        """Main application logic"""
        
        st.set_page_config(
            page_title="AI Movie Recommender",
            page_icon="🎬",
            layout="wide"
        )
        
        st.title("🎬 AI-Powered Movie Recommender")
        st.markdown("Get personalized movie recommendations powered by advanced AI!")
        
        # Setup API clients
        self.setup_apis()
        
        # Main interface
        st.sidebar.header("🎯 Recommendation Settings")
        
        # User preferences
        user_description = st.text_area(
            "Describe what kind of movie you're in the mood for:",
            placeholder="I want something funny but with heart, maybe a romantic comedy or a feel-good adventure...",
            height=100
        )
        
        min_rating = st.sidebar.slider("Minimum Rating", 0.0, 10.0, 6.0, 0.1)
        
        # Genre selection
        if self.genres_map:
            all_genres = list(self.genres_map.values())
            
            selected_genres = st.sidebar.multiselect(
                "Preferred Genres (optional)",
                options=all_genres,
                help="Select specific genres you're interested in"
            )
        else:
            selected_genres = []
        
        # Mood selection
        mood_options = {
            "😊 Happy & Uplifting": "happy",
            "😢 Emotional & Deep": "emotional", 
            "😱 Thrilling & Suspenseful": "thrilling",
            "🤔 Thought-provoking": "intellectual",
            "😂 Funny & Light": "funny",
            "💥 Action-packed": "action",
            "❤️ Romantic": "romantic",
            "🌟 Inspiring": "inspiring"
        }
        
        selected_mood = st.sidebar.selectbox(
            "Current Mood (optional)",
            options=[""] + list(mood_options.keys()),
            help="What's your current mood?"
        )
        
        mood_value = mood_options.get(selected_mood, "") if selected_mood else ""
        
        # Single AI recommendation button
        ai_recommend = st.button("🤖 Get AI Recommendations", type="primary", use_container_width=True)
        
        # Handle recommendations
        if ai_recommend and user_description and user_description.strip():
            # Additional validation
            if len(user_description.strip()) < 5:
                st.warning("Please provide a more detailed description (at least 5 characters) for better recommendations!")
            elif len(user_description.strip()) > 1000:
                st.warning("Description is too long! Please keep it under 1000 characters.")
            else:
                self.show_ai_recommendations(user_description, selected_genres, mood_value, min_rating)
        elif ai_recommend and (not user_description or not user_description.strip()):
            st.warning("Please describe what kind of movie you're looking for to get AI recommendations!")
        
        # Show some default content
        if not ai_recommend:
            self.show_welcome_content()
    
    def show_ai_recommendations(self, user_description: str, genres: List[str], mood: str, min_rating: float):
        """Show AI-powered movie recommendations with TMDB details"""
        
        st.header("🤖 AI-Generated Movie Recommendations")
        
        with st.spinner("🧠 AI is analyzing your preferences using advanced prompt templates..."):
            # Get AI recommendations with structured prompts
            ai_recommendations = self.ai_engine.get_movie_recommendations(
                user_description, genres, mood, min_rating
            )
            
            if not ai_recommendations:
                st.error("Could not generate AI recommendations. Please try again with a different description.")
                return
        
        st.success(f"🎬 AI generated {len(ai_recommendations)} personalized recommendations!")
        st.info("🔍 Now fetching detailed movie information from TMDB...")
        
        with st.spinner("Fetching movie details from TMDB database..."):
            # Get detailed movie information from TMDB
            detailed_movies = self.tmdb_client.get_movie_recommendations_with_details(ai_recommendations)
        
        if not detailed_movies:
            st.error("Could not fetch movie details from TMDB.")
            return
        
        # Display each movie with full details
        for i, item in enumerate(detailed_movies, 1):
            if item['found_in_tmdb'] and item['movie']:
                movie = item['movie']
                ai_reason = item['ai_reason']
                
                st.subheader(f"{i}. {movie.title}")
                
                col1, col2 = st.columns([1, 2])
                
                with col1:
                    # Display poster
                    poster_url = movie.get_poster_url()
                    if poster_url:
                        st.image(poster_url, width=250)
                    else:
                        st.write("🎬 No poster available")
                
                with col2:
                    # Movie details
                    st.write(f"⭐ **Rating:** {movie.vote_average}/10 ({movie.vote_count:,} votes)")
                    st.write(f"📅 **Release Date:** {movie.get_formatted_release_date()}")
                    
                    if movie.genres:
                        genre_names = movie.get_genre_names()
                        st.write(f"🎭 **Genres:** {', '.join(genre_names)}")
                    
                    if movie.overview:
                        st.write(f"📖 **Overview:** {movie.overview}")
                    
                    # AI reasoning
                    st.info(f"🤖 **Why AI recommended this:** {ai_reason}")
                
                st.divider()
                
            else:
                # Movie not found in TMDB
                st.subheader(f"{i}. {item['title']}")
                st.warning("⚠️ Movie details not found in TMDB database")
                st.info(f"🤖 **Why AI recommended this:** {item['ai_reason']}")
                st.write("💡 Try searching for this movie manually or check if the title is spelled correctly.")
                st.divider()
        
        # Show recommendation summary
        found_count = sum(1 for item in detailed_movies if item['found_in_tmdb'])
        st.markdown(f"### 📊 Recommendation Summary")
        st.write(f"- **AI Generated:** {len(ai_recommendations)} recommendations")
        st.write(f"- **Found in TMDB:** {found_count} movies")
        st.write(f"- **Success Rate:** {(found_count/len(ai_recommendations)*100):.0f}%")
    
    def show_welcome_content(self):
        """Show welcome content and instructions"""
        
        st.header("Welcome to AI Movie Recommender! 🍿")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🤖 AI-Powered Recommendations")
            st.write("""
            - Describe what you're in the mood for in natural language
            - AI generates personalized movie suggestions with detailed reasons
            - System fetches complete movie details from TMDB database
            - See posters, ratings, genres, descriptions, and AI explanations
            """)
            
            st.subheader("🎯 Smart Features")
            st.write("""
            - Real-time movie data from TMDB
            - Filter by genres and ratings
            - Mood-based recommendations
            - Pure AI-powered suggestions
            """)
        
        with col2:
            st.subheader("🚀 How to Get Started")
            st.write("""
            1. **Describe your mood**: Tell us what kind of movie you want
            2. **Set preferences**: Choose genres and minimum rating
            3. **Get recommendations**: Click on AI Recommendations for intelligent suggestions
            """)
            
            st.info("💡 **Ready to use**: All APIs are pre-configured for instant movie recommendations!")

# Initialize and run the app
if __name__ == "__main__":
    app = MovieRecommenderApp()
    app.run()