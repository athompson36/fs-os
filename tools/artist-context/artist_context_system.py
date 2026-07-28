"""Artist Context System - AI-powered learning of artist sensibilities.

This system maintains a growing context file that learns:
- Musical preferences (genres, moods, vibes)
- Production preferences (techniques, tools, effects)
- Songwriting patterns (themes, structures, instrumentation)
- Creative aspirations and goals
- Strengths and weaknesses
- What they like about specific songs

Similar to streaming platform algorithms, it continuously learns and adapts.
"""
from __future__ import annotations

import json
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass, field, asdict
from typing import Optional, Literal
from collections import defaultdict


@dataclass
class PreferenceScore:
    """Score for a specific preference (genre, mood, technique, etc.).
    
    Attributes:
        value: The preference value (e.g., "House", "Energetic")
        score: Confidence score (0.0-1.0)
        sources: Where this preference was learned from
        last_reinforced: When last reinforced
        examples: Example songs/projects that demonstrate this
    """
    value: str
    score: float
    sources: list[str] = field(default_factory=list)
    last_reinforced: str = field(default_factory=lambda: datetime.now().isoformat())
    examples: list[str] = field(default_factory=list)
    
    def reinforce(self, source: str, strength: float = 0.1):
        """Reinforce this preference."""
        self.score = min(1.0, self.score + strength)
        if source not in self.sources:
            self.sources.append(source)
        self.last_reinforced = datetime.now().isoformat()
    
    def decay(self, amount: float = 0.05):
        """Decay score over time if not reinforced."""
        self.score = max(0.0, self.score - amount)


@dataclass
class SongAnalysis:
    """What the artist likes about a specific song.
    
    Attributes:
        song_title: Song title
        artist: Artist name
        what_they_like: Specific elements they like
        analysis_date: When analyzed
        tags: Musical tags (genre, mood, vibe)
        technical_elements: Production/mixing elements
        emotional_response: How it makes them feel
        inspiration_for: What they want to apply from this
    """
    song_title: str
    artist: str
    what_they_like: list[str]
    analysis_date: str
    tags: list[str] = field(default_factory=list)
    technical_elements: list[str] = field(default_factory=list)
    emotional_response: list[str] = field(default_factory=list)
    inspiration_for: list[str] = field(default_factory=list)


@dataclass
class ProjectInsight:
    """Insights learned from artist's projects.
    
    Attributes:
        project_name: Project name
        discovered_patterns: Patterns discovered
        techniques_used: Production techniques
        themes: Lyrical/musical themes
        strengths_shown: Demonstrated strengths
        areas_for_growth: Areas to develop
        timestamp: When analyzed
    """
    project_name: str
    discovered_patterns: list[str]
    techniques_used: list[str]
    themes: list[str]
    strengths_shown: list[str]
    areas_for_growth: list[str]
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class CreativeGoal:
    """Artist's creative goal or aspiration.
    
    Attributes:
        goal: The goal description
        category: Goal category (technical, creative, career)
        priority: Priority level (high, medium, low)
        progress: Current progress notes
        milestones: Achieved milestones
        created: When goal was created
        updated: Last update
    """
    goal: str
    category: Literal['technical', 'creative', 'career', 'learning']
    priority: Literal['high', 'medium', 'low']
    progress: list[str] = field(default_factory=list)
    milestones: list[str] = field(default_factory=list)
    created: str = field(default_factory=lambda: datetime.now().isoformat())
    updated: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class ArtistContext:
    """Complete artist context profile.
    
    This is the main context file that continuously grows and evolves.
    """
    artist_name: str
    
    # Musical preferences (learned from library, projects, interactions)
    genre_preferences: dict[str, PreferenceScore] = field(default_factory=dict)
    mood_preferences: dict[str, PreferenceScore] = field(default_factory=dict)
    vibe_preferences: dict[str, PreferenceScore] = field(default_factory=dict)
    
    # Production preferences
    production_techniques: dict[str, PreferenceScore] = field(default_factory=dict)
    favorite_tools: dict[str, PreferenceScore] = field(default_factory=dict)
    mix_preferences: dict[str, PreferenceScore] = field(default_factory=dict)
    
    # Songwriting patterns
    lyrical_themes: dict[str, PreferenceScore] = field(default_factory=dict)
    song_structures: dict[str, PreferenceScore] = field(default_factory=dict)
    instrumentation: dict[str, PreferenceScore] = field(default_factory=dict)
    
    # Song analyses (what they like about specific songs)
    song_analyses: list[SongAnalysis] = field(default_factory=list)
    
    # Project insights
    project_insights: list[ProjectInsight] = field(default_factory=list)
    
    # Creative goals and aspirations
    creative_goals: list[CreativeGoal] = field(default_factory=list)
    
    # Strengths and weaknesses
    identified_strengths: dict[str, PreferenceScore] = field(default_factory=dict)
    areas_for_growth: dict[str, PreferenceScore] = field(default_factory=dict)
    
    # Interaction history
    questionnaire_completed: bool = False
    questionnaire_date: Optional[str] = None
    total_interactions: int = 0
    last_updated: str = field(default_factory=lambda: datetime.now().isoformat())
    
    # Learning metadata
    confidence_level: float = 0.0  # Overall confidence in understanding artist
    
    def update_preference(
        self,
        category: str,
        value: str,
        strength: float = 0.1,
        source: str = "interaction",
        example: Optional[str] = None
    ):
        """Update a preference score."""
        # Get the appropriate preference dict
        pref_dict = getattr(self, category, None)
        if pref_dict is None:
            return
        
        # Create or update preference
        if value not in pref_dict:
            pref_dict[value] = PreferenceScore(value=value, score=strength, sources=[source])
        else:
            pref_dict[value].reinforce(source, strength)
        
        # Add example if provided
        if example and example not in pref_dict[value].examples:
            pref_dict[value].examples.append(example)
        
        # Update metadata
        self.last_updated = datetime.now().isoformat()
        self.total_interactions += 1
        self._recalculate_confidence()
    
    def add_song_analysis(self, analysis: SongAnalysis):
        """Add analysis of what artist likes about a song."""
        self.song_analyses.append(analysis)
        
        # Learn from the analysis
        for tag in analysis.tags:
            # Determine category
            if any(genre in tag.lower() for genre in ['house', 'techno', 'ambient', 'jazz', 'rock']):
                self.update_preference('genre_preferences', tag, 0.15, 'song_analysis', f"{analysis.song_title} - {analysis.artist}")
            elif any(mood in tag.lower() for mood in ['happy', 'sad', 'energetic', 'calm', 'dark']):
                self.update_preference('mood_preferences', tag, 0.15, 'song_analysis', f"{analysis.song_title} - {analysis.artist}")
        
        # Learn from technical elements
        for element in analysis.technical_elements:
            self.update_preference('production_techniques', element, 0.15, 'song_analysis', f"{analysis.song_title} - {analysis.artist}")
        
        self._recalculate_confidence()
    
    def add_project_insight(self, insight: ProjectInsight):
        """Add insights from artist's project."""
        self.project_insights.append(insight)
        
        # Learn from patterns
        for pattern in insight.discovered_patterns:
            self.update_preference('song_structures', pattern, 0.2, 'project_analysis', insight.project_name)
        
        # Learn from techniques
        for technique in insight.techniques_used:
            self.update_preference('production_techniques', technique, 0.2, 'project_analysis', insight.project_name)
        
        # Update strengths
        for strength in insight.strengths_shown:
            self.update_preference('identified_strengths', strength, 0.2, 'project_analysis', insight.project_name)
        
        # Update areas for growth
        for area in insight.areas_for_growth:
            self.update_preference('areas_for_growth', area, 0.15, 'project_analysis', insight.project_name)
        
        self._recalculate_confidence()
    
    def add_goal(self, goal: CreativeGoal):
        """Add creative goal."""
        self.creative_goals.append(goal)
        self.last_updated = datetime.now().isoformat()
    
    def get_top_preferences(self, category: str, limit: int = 10) -> list[PreferenceScore]:
        """Get top preferences in a category."""
        pref_dict = getattr(self, category, None)
        if pref_dict is None:
            return []
        
        # Sort by score (highest first)
        sorted_prefs = sorted(pref_dict.values(), key=lambda p: p.score, reverse=True)
        return sorted_prefs[:limit]
    
    def get_profile_summary(self) -> dict:
        """Get human-readable profile summary."""
        summary = {
            'artist_name': self.artist_name,
            'confidence_level': f"{self.confidence_level:.1%}",
            'total_interactions': self.total_interactions,
            'last_updated': self.last_updated,
            
            'top_genres': [p.value for p in self.get_top_preferences('genre_preferences', 5)],
            'top_moods': [p.value for p in self.get_top_preferences('mood_preferences', 5)],
            'top_vibes': [p.value for p in self.get_top_preferences('vibe_preferences', 5)],
            
            'favorite_techniques': [p.value for p in self.get_top_preferences('production_techniques', 5)],
            'favorite_tools': [p.value for p in self.get_top_preferences('favorite_tools', 5)],
            
            'key_strengths': [p.value for p in self.get_top_preferences('identified_strengths', 3)],
            'growth_areas': [p.value for p in self.get_top_preferences('areas_for_growth', 3)],
            
            'analyzed_songs': len(self.song_analyses),
            'project_insights': len(self.project_insights),
            'active_goals': len([g for g in self.creative_goals if g.priority == 'high']),
        }
        
        return summary
    
    def _recalculate_confidence(self):
        """Recalculate overall confidence level."""
        # Factors that increase confidence:
        # - Number of interactions
        # - Number of song analyses
        # - Number of project insights
        # - Questionnaire completion
        # - Diversity of learned preferences
        
        base_confidence = 0.0
        
        # Interaction count (up to 30%)
        base_confidence += min(0.30, self.total_interactions * 0.01)
        
        # Song analyses (up to 20%)
        base_confidence += min(0.20, len(self.song_analyses) * 0.05)
        
        # Project insights (up to 20%)
        base_confidence += min(0.20, len(self.project_insights) * 0.05)
        
        # Questionnaire (20%)
        if self.questionnaire_completed:
            base_confidence += 0.20
        
        # Diversity of preferences (up to 10%)
        total_prefs = (
            len(self.genre_preferences) +
            len(self.mood_preferences) +
            len(self.production_techniques)
        )
        base_confidence += min(0.10, total_prefs * 0.005)
        
        self.confidence_level = min(1.0, base_confidence)
    
    def save(self, filepath: Path):
        """Save context to JSON file."""
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert to dict for JSON serialization
        data = {
            'artist_name': self.artist_name,
            'genre_preferences': {k: asdict(v) for k, v in self.genre_preferences.items()},
            'mood_preferences': {k: asdict(v) for k, v in self.mood_preferences.items()},
            'vibe_preferences': {k: asdict(v) for k, v in self.vibe_preferences.items()},
            'production_techniques': {k: asdict(v) for k, v in self.production_techniques.items()},
            'favorite_tools': {k: asdict(v) for k, v in self.favorite_tools.items()},
            'mix_preferences': {k: asdict(v) for k, v in self.mix_preferences.items()},
            'lyrical_themes': {k: asdict(v) for k, v in self.lyrical_themes.items()},
            'song_structures': {k: asdict(v) for k, v in self.song_structures.items()},
            'instrumentation': {k: asdict(v) for k, v in self.instrumentation.items()},
            'song_analyses': [asdict(a) for a in self.song_analyses],
            'project_insights': [asdict(i) for i in self.project_insights],
            'creative_goals': [asdict(g) for g in self.creative_goals],
            'identified_strengths': {k: asdict(v) for k, v in self.identified_strengths.items()},
            'areas_for_growth': {k: asdict(v) for k, v in self.areas_for_growth.items()},
            'questionnaire_completed': self.questionnaire_completed,
            'questionnaire_date': self.questionnaire_date,
            'total_interactions': self.total_interactions,
            'last_updated': self.last_updated,
            'confidence_level': self.confidence_level,
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    @staticmethod
    def load(filepath: Path) -> ArtistContext:
        """Load context from JSON file."""
        with open(filepath) as f:
            data = json.load(f)
        
        # Helper to convert dict to PreferenceScore
        def to_pref_score(d: dict) -> PreferenceScore:
            return PreferenceScore(**d)
        
        context = ArtistContext(
            artist_name=data['artist_name'],
            genre_preferences={k: to_pref_score(v) for k, v in data.get('genre_preferences', {}).items()},
            mood_preferences={k: to_pref_score(v) for k, v in data.get('mood_preferences', {}).items()},
            vibe_preferences={k: to_pref_score(v) for k, v in data.get('vibe_preferences', {}).items()},
            production_techniques={k: to_pref_score(v) for k, v in data.get('production_techniques', {}).items()},
            favorite_tools={k: to_pref_score(v) for k, v in data.get('favorite_tools', {}).items()},
            mix_preferences={k: to_pref_score(v) for k, v in data.get('mix_preferences', {}).items()},
            lyrical_themes={k: to_pref_score(v) for k, v in data.get('lyrical_themes', {}).items()},
            song_structures={k: to_pref_score(v) for k, v in data.get('song_structures', {}).items()},
            instrumentation={k: to_pref_score(v) for k, v in data.get('instrumentation', {}).items()},
            song_analyses=[SongAnalysis(**a) for a in data.get('song_analyses', [])],
            project_insights=[ProjectInsight(**i) for i in data.get('project_insights', [])],
            creative_goals=[CreativeGoal(**g) for g in data.get('creative_goals', [])],
            identified_strengths={k: to_pref_score(v) for k, v in data.get('identified_strengths', {}).items()},
            areas_for_growth={k: to_pref_score(v) for k, v in data.get('areas_for_growth', {}).items()},
            questionnaire_completed=data.get('questionnaire_completed', False),
            questionnaire_date=data.get('questionnaire_date'),
            total_interactions=data.get('total_interactions', 0),
            last_updated=data.get('last_updated', datetime.now().isoformat()),
            confidence_level=data.get('confidence_level', 0.0),
        )
        
        return context


class ArtistContextManager:
    """Manage artist context learning and updates."""
    
    def __init__(self, context_file: Path):
        """Initialize manager.
        
        Args:
            context_file: Path to artist context JSON file
        """
        self.context_file = Path(context_file)
        
        if self.context_file.exists():
            self.context = ArtistContext.load(self.context_file)
        else:
            # Create new context
            self.context = ArtistContext(artist_name="Artist")
    
    def learn_from_library(self, tracks: list) -> dict:
        """Learn from music library analysis.
        
        Analyzes track metadata to infer preferences.
        
        Args:
            tracks: List of track records
            
        Returns:
            Learning summary
        """
        learned = {
            'genres': defaultdict(int),
            'moods': defaultdict(int),
            'vibes': defaultdict(int),
        }
        
        for track in tracks:
            # Learn from genres
            for genre in getattr(track, 'genre_tags', []):
                learned['genres'][genre] += 1
                self.context.update_preference(
                    'genre_preferences',
                    genre,
                    strength=0.05,
                    source='library_analysis',
                    example=track.title if hasattr(track, 'title') else str(track.path)
                )
            
            # Learn from moods
            for mood in getattr(track, 'mood_tags', []):
                learned['moods'][mood] += 1
                self.context.update_preference(
                    'mood_preferences',
                    mood,
                    strength=0.05,
                    source='library_analysis',
                    example=track.title if hasattr(track, 'title') else str(track.path)
                )
            
            # Learn from vibes
            for vibe in getattr(track, 'vibe_tags', []):
                learned['vibes'][vibe] += 1
                self.context.update_preference(
                    'vibe_preferences',
                    vibe,
                    strength=0.05,
                    source='library_analysis',
                    example=track.title if hasattr(track, 'title') else str(track.path)
                )
        
        self.save()
        
        return {
            'genres_discovered': len(learned['genres']),
            'moods_discovered': len(learned['moods']),
            'vibes_discovered': len(learned['vibes']),
            'top_genre': max(learned['genres'].items(), key=lambda x: x[1])[0] if learned['genres'] else None,
        }
    
    def learn_from_project(self, project_path: Path) -> ProjectInsight:
        """Learn from a specific project.
        
        Analyzes project structure, files, and metadata.
        
        Args:
            project_path: Path to project directory
            
        Returns:
            Project insight
        """
        # Scan project for insights
        patterns = []
        techniques = []
        themes = []
        
        # Check for common project patterns
        if (project_path / "stems").exists():
            techniques.append("Stem-based production")
        
        if (project_path / "MIDI").exists() or any(project_path.glob("*.mid")):
            techniques.append("MIDI sequencing")
        
        if any(project_path.glob("*.gp*")):  # Guitar Pro files
            techniques.append("Guitar/tab notation")
        
        # Create insight
        insight = ProjectInsight(
            project_name=project_path.name,
            discovered_patterns=patterns,
            techniques_used=techniques,
            themes=themes,
            strengths_shown=[],
            areas_for_growth=[]
        )
        
        self.context.add_project_insight(insight)
        self.save()
        
        return insight
    
    def add_song_feedback(
        self,
        song_title: str,
        artist: str,
        what_they_like: list[str],
        tags: Optional[list[str]] = None,
        technical_elements: Optional[list[str]] = None,
        emotional_response: Optional[list[str]] = None
    ) -> SongAnalysis:
        """Add feedback about what artist likes in a song.
        
        Args:
            song_title: Song title
            artist: Artist name
            what_they_like: List of specific things they like
            tags: Musical tags
            technical_elements: Production elements
            emotional_response: How it makes them feel
            
        Returns:
            Song analysis
        """
        analysis = SongAnalysis(
            song_title=song_title,
            artist=artist,
            what_they_like=what_they_like,
            analysis_date=datetime.now().isoformat(),
            tags=tags or [],
            technical_elements=technical_elements or [],
            emotional_response=emotional_response or []
        )
        
        self.context.add_song_analysis(analysis)
        self.save()
        
        return analysis
    
    def get_recommendations(self) -> dict:
        """Get AI-powered recommendations based on learned context.
        
        Returns:
            Recommendations dict
        """
        profile = self.context.get_profile_summary()
        
        recommendations = {
            'suggested_genres_to_explore': [],
            'production_techniques_to_try': [],
            'learning_resources': [],
            'collaboration_ideas': [],
        }
        
        # Suggest genres based on top preferences
        top_genres = self.context.get_top_preferences('genre_preferences', 3)
        for genre_pref in top_genres:
            # Suggest related genres
            if 'House' in genre_pref.value:
                recommendations['suggested_genres_to_explore'].extend(['Tech House', 'Deep House', 'Progressive House'])
            elif 'Techno' in genre_pref.value:
                recommendations['suggested_genres_to_explore'].extend(['Minimal Techno', 'Industrial Techno'])
        
        # Suggest techniques based on identified strengths
        strengths = self.context.get_top_preferences('identified_strengths', 3)
        if any('rhythm' in s.value.lower() for s in strengths):
            recommendations['production_techniques_to_try'].append('Polyrhythmic patterns')
            recommendations['production_techniques_to_try'].append('Groove quantization experiments')
        
        return recommendations
    
    def save(self):
        """Save context to file."""
        self.context.save(self.context_file)
    
    def get_summary(self) -> str:
        """Get human-readable summary."""
        profile = self.context.get_profile_summary()
        
        lines = []
        lines.append(f"Artist Context: {profile['artist_name']}")
        lines.append(f"Confidence Level: {profile['confidence_level']}")
        lines.append(f"Total Interactions: {profile['total_interactions']}")
        lines.append("")
        
        lines.append("Top Musical Preferences:")
        lines.append(f"  Genres: {', '.join(profile['top_genres'][:5])}")
        lines.append(f"  Moods: {', '.join(profile['top_moods'][:5])}")
        lines.append(f"  Vibes: {', '.join(profile['top_vibes'][:5])}")
        lines.append("")
        
        lines.append("Production:")
        lines.append(f"  Favorite Techniques: {', '.join(profile['favorite_techniques'][:5])}")
        lines.append(f"  Favorite Tools: {', '.join(profile['favorite_tools'][:5])}")
        lines.append("")
        
        lines.append("Creative Profile:")
        lines.append(f"  Key Strengths: {', '.join(profile['key_strengths'])}")
        lines.append(f"  Growth Areas: {', '.join(profile['growth_areas'])}")
        lines.append("")
        
        lines.append(f"Learning Progress:")
        lines.append(f"  Songs Analyzed: {profile['analyzed_songs']}")
        lines.append(f"  Projects Reviewed: {profile['project_insights']}")
        lines.append(f"  Active Goals: {profile['active_goals']}")
        
        return "\n".join(lines)
