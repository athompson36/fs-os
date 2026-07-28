"""Interactive questionnaire for learning artist sensibilities.

This questionnaire helps the AI understand:
- What the artist likes and why
- Creative goals and aspirations
- Strengths and weaknesses
- Specific song preferences and reasons
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Callable
from datetime import datetime

from .artist_context_system import (
    ArtistContext,
    SongAnalysis,
    CreativeGoal,
    PreferenceScore
)


@dataclass
class Question:
    """Single questionnaire question.
    
    Attributes:
        id: Question ID
        text: Question text
        category: Category (preferences, goals, songs, technical)
        question_type: Type (multiple_choice, free_text, rating, song_analysis)
        options: Multiple choice options
        follow_up: Follow-up questions based on answer
    """
    id: str
    text: str
    category: str
    question_type: str
    options: Optional[list[str]] = None
    follow_up: Optional[dict] = None


class ArtistQuestionnaire:
    """Interactive questionnaire for learning artist sensibilities."""
    
    def __init__(self):
        """Initialize questionnaire."""
        self.questions = self._build_questions()
        self.responses = {}
    
    def _build_questions(self) -> list[Question]:
        """Build questionnaire questions."""
        questions = []
        
        # Musical Preferences
        questions.append(Question(
            id="genres",
            text="What are your top 3-5 favorite music genres?",
            category="preferences",
            question_type="multiple_choice",
            options=[
                "House", "Techno", "Ambient", "Electronic", "Jazz", "Rock",
                "Hip Hop", "R&B", "Pop", "Classical", "Metal", "Indie",
                "Folk", "Country", "Reggae", "Soul", "Funk", "Blues"
            ]
        ))
        
        questions.append(Question(
            id="genre_reasons",
            text="What do you love about these genres? (e.g., the energy, the rhythms, the textures)",
            category="preferences",
            question_type="free_text"
        ))
        
        questions.append(Question(
            id="moods",
            text="What moods or feelings do you gravitate toward in music?",
            category="preferences",
            question_type="multiple_choice",
            options=[
                "Energetic", "Calm", "Dark", "Uplifting", "Melancholy",
                "Aggressive", "Dreamy", "Hypnotic", "Euphoric", "Introspective"
            ]
        ))
        
        # Song Analysis
        questions.append(Question(
            id="favorite_song_1",
            text="Name a song you absolutely love:",
            category="songs",
            question_type="song_analysis"
        ))
        
        questions.append(Question(
            id="favorite_song_1_reasons",
            text="What specifically do you love about this song?",
            category="songs",
            question_type="free_text",
            follow_up={
                "production": "What about the production draws you in?",
                "arrangement": "What about the arrangement works for you?",
                "emotion": "What emotion does it evoke?"
            }
        ))
        
        questions.append(Question(
            id="favorite_song_2",
            text="Name another song you love (different style):",
            category="songs",
            question_type="song_analysis"
        ))
        
        questions.append(Question(
            id="favorite_song_2_reasons",
            text="What makes this song special to you?",
            category="songs",
            question_type="free_text"
        ))
        
        # Production & Technical
        questions.append(Question(
            id="production_elements",
            text="What production elements catch your attention? (Select all that apply)",
            category="technical",
            question_type="multiple_choice",
            options=[
                "Big basslines", "Intricate drums", "Layered synths", "Space and reverb",
                "Tight compression", "Dynamic range", "Stereo width", "Distortion/saturation",
                "Clean mixes", "Lo-fi textures", "Vocal processing", "Sound design"
            ]
        ))
        
        questions.append(Question(
            id="favorite_tools",
            text="What are your favorite tools/plugins/instruments?",
            category="technical",
            question_type="free_text"
        ))
        
        questions.append(Question(
            id="techniques_want_learn",
            text="What production techniques do you want to master?",
            category="technical",
            question_type="free_text"
        ))
        
        # Creative Goals
        questions.append(Question(
            id="creative_vision",
            text="Describe your creative vision - what do you want your music to sound like?",
            category="goals",
            question_type="free_text"
        ))
        
        questions.append(Question(
            id="artistic_goals",
            text="What are your top 3 artistic goals?",
            category="goals",
            question_type="free_text"
        ))
        
        questions.append(Question(
            id="inspiration_sources",
            text="What inspires you? (life, art, nature, other music, etc.)",
            category="goals",
            question_type="free_text"
        ))
        
        # Strengths & Growth
        questions.append(Question(
            id="perceived_strengths",
            text="What do you think you're best at musically?",
            category="strengths",
            question_type="free_text"
        ))
        
        questions.append(Question(
            id="growth_areas",
            text="What areas do you want to improve?",
            category="strengths",
            question_type="free_text"
        ))
        
        questions.append(Question(
            id="challenges",
            text="What challenges do you face in your creative process?",
            category="strengths",
            question_type="free_text"
        ))
        
        # Songwriting
        questions.append(Question(
            id="lyrical_themes",
            text="If you write lyrics, what themes do you explore?",
            category="songwriting",
            question_type="free_text"
        ))
        
        questions.append(Question(
            id="song_structures",
            text="Do you prefer traditional song structures or experimental forms?",
            category="songwriting",
            question_type="multiple_choice",
            options=[
                "Traditional (verse-chorus-verse)",
                "Experimental/abstract",
                "Mix of both",
                "Depends on the project"
            ]
        ))
        
        # Workflow
        questions.append(Question(
            id="creative_process",
            text="Describe your creative process - how do you start a track?",
            category="workflow",
            question_type="free_text"
        ))
        
        questions.append(Question(
            id="finish_rate",
            text="Do you finish most tracks you start?",
            category="workflow",
            question_type="multiple_choice",
            options=[
                "Yes, I finish almost everything",
                "About half",
                "I struggle to finish tracks",
                "It varies by project"
            ]
        ))
        
        return questions
    
    def conduct_questionnaire(
        self,
        context: ArtistContext,
        response_callback: Optional[Callable] = None
    ) -> dict:
        """Conduct the questionnaire and update context.
        
        Args:
            context: Artist context to update
            response_callback: Optional callback for each response
            
        Returns:
            Summary of learned information
        """
        print("=== Artist Sensibilities Questionnaire ===\n")
        print("This questionnaire helps me understand your musical preferences,")
        print("creative goals, and what you specifically love about music.\n")
        print("Take your time - the more detail you provide, the better I can")
        print("assist with your creative process.\n")
        
        learned_summary = {
            'genres': [],
            'moods': [],
            'production_elements': [],
            'songs_analyzed': 0,
            'goals_added': 0,
            'strengths_identified': 0,
            'growth_areas_identified': 0
        }
        
        for question in self.questions:
            print(f"\n{question.text}")
            
            if question.question_type == "multiple_choice" and question.options:
                print("Options:")
                for i, option in enumerate(question.options, 1):
                    print(f"  {i}. {option}")
                print("(Enter numbers separated by commas, or type answer)")
            
            # In real implementation, this would get user input
            # For now, we'll simulate the response processing
            response = input("> ")
            
            if response_callback:
                response_callback(question.id, response)
            
            # Process response and update context
            self._process_response(question, response, context, learned_summary)
        
        # Mark questionnaire as completed
        context.questionnaire_completed = True
        context.questionnaire_date = datetime.now().isoformat()
        
        return learned_summary
    
    def _process_response(
        self,
        question: Question,
        response: str,
        context: ArtistContext,
        summary: dict
    ):
        """Process a questionnaire response."""
        if not response or response.strip() == "":
            return
        
        if question.id == "genres":
            # Parse genre responses
            genres = self._parse_list_response(response, question.options)
            for genre in genres:
                context.update_preference(
                    'genre_preferences',
                    genre,
                    strength=0.3,
                    source='questionnaire'
                )
                summary['genres'].append(genre)
        
        elif question.id == "genre_reasons":
            # Learn from reasoning
            if "energy" in response.lower():
                context.update_preference('mood_preferences', 'Energetic', 0.2, 'questionnaire')
            if "rhythm" in response.lower():
                context.update_preference('identified_strengths', 'Rhythmic sensitivity', 0.2, 'questionnaire')
        
        elif question.id == "moods":
            moods = self._parse_list_response(response, question.options)
            for mood in moods:
                context.update_preference('mood_preferences', mood, 0.3, 'questionnaire')
                summary['moods'].append(mood)
        
        elif question.id == "production_elements":
            elements = self._parse_list_response(response, question.options)
            for element in elements:
                context.update_preference('production_techniques', element, 0.2, 'questionnaire')
                summary['production_elements'].append(element)
        
        elif question.id.startswith("favorite_song_"):
            # Store for song analysis
            self.responses[question.id] = response
        
        elif question.id.endswith("_reasons"):
            # Create song analysis
            song_id = question.id.replace("_reasons", "")
            if song_id in self.responses:
                song_info = self.responses[song_id]
                
                # Parse song info (format: "Title - Artist")
                if " - " in song_info:
                    title, artist = song_info.split(" - ", 1)
                else:
                    title = song_info
                    artist = "Unknown"
                
                analysis = SongAnalysis(
                    song_title=title,
                    artist=artist,
                    what_they_like=[response],
                    analysis_date=datetime.now().isoformat()
                )
                
                context.add_song_analysis(analysis)
                summary['songs_analyzed'] += 1
        
        elif question.id == "artistic_goals":
            # Parse multiple goals
            goals = [g.strip() for g in response.split('\n') if g.strip()]
            for goal_text in goals[:3]:  # Top 3
                goal = CreativeGoal(
                    goal=goal_text,
                    category='creative',
                    priority='high'
                )
                context.add_goal(goal)
                summary['goals_added'] += 1
        
        elif question.id == "perceived_strengths":
            strengths = [s.strip() for s in response.split(',') if s.strip()]
            for strength in strengths:
                context.update_preference('identified_strengths', strength, 0.3, 'questionnaire')
                summary['strengths_identified'] += 1
        
        elif question.id == "growth_areas":
            areas = [a.strip() for a in response.split(',') if a.strip()]
            for area in areas:
                context.update_preference('areas_for_growth', area, 0.3, 'questionnaire')
                summary['growth_areas_identified'] += 1
    
    def _parse_list_response(self, response: str, options: Optional[list[str]] = None) -> list[str]:
        """Parse list response (comma-separated or numbers)."""
        result = []
        
        # Try to parse as numbers first
        if options:
            try:
                numbers = [int(n.strip()) for n in response.split(',')]
                for num in numbers:
                    if 1 <= num <= len(options):
                        result.append(options[num - 1])
            except ValueError:
                pass
        
        # If not numbers, parse as comma-separated text
        if not result:
            result = [item.strip() for item in response.split(',') if item.strip()]
        
        return result


def create_quick_questionnaire() -> list[Question]:
    """Create a shorter questionnaire for quick onboarding.
    
    Returns:
        List of essential questions
    """
    return [
        Question(
            id="quick_genres",
            text="What are your top 3 favorite genres?",
            category="preferences",
            question_type="free_text"
        ),
        Question(
            id="quick_song",
            text="Name one song you love and why:",
            category="songs",
            question_type="free_text"
        ),
        Question(
            id="quick_goal",
            text="What's your main creative goal right now?",
            category="goals",
            question_type="free_text"
        ),
        Question(
            id="quick_strength",
            text="What are you best at musically?",
            category="strengths",
            question_type="free_text"
        ),
        Question(
            id="quick_challenge",
            text="What's your biggest creative challenge?",
            category="strengths",
            question_type="free_text"
        )
    ]
