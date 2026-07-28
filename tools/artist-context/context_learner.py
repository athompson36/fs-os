"""Context learner - continuously learns from interactions and FS-OS data.

This module integrates with:
- Music library metadata (flyover-music-intelligence)
- Project files and structures
- User interactions with Cursor agent
- Plugin usage patterns
- Hardware configurations
"""
from __future__ import annotations

from pathlib import Path
from typing import Optional, Any
from collections import Counter
from datetime import datetime

from .artist_context_system import (
    ArtistContext,
    ArtistContextManager,
    ProjectInsight
)


class FSContextLearner:
    """Learn artist context from FS-OS data and interactions."""
    
    def __init__(self, context_manager: ArtistContextManager):
        """Initialize learner.
        
        Args:
            context_manager: Artist context manager
        """
        self.context_manager = context_manager
        self.context = context_manager.context
    
    def learn_from_projects_dir(self, projects_dir: Path) -> dict:
        """Learn from Projects directory.
        
        Args:
            projects_dir: Path to Projects directory
            
        Returns:
            Learning summary
        """
        summary = {
            'projects_analyzed': 0,
            'patterns_discovered': [],
            'techniques_identified': []
        }
        
        if not projects_dir.exists():
            return summary
        
        # Scan each project
        for project_path in projects_dir.iterdir():
            if not project_path.is_dir():
                continue
            
            # Skip hidden/system directories
            if project_path.name.startswith('.'):
                continue
            
            # Learn from project
            insight = self.context_manager.learn_from_project(project_path)
            summary['projects_analyzed'] += 1
            summary['patterns_discovered'].extend(insight.discovered_patterns)
            summary['techniques_identified'].extend(insight.techniques_used)
        
        return summary
    
    def learn_from_plugin_inventory(self, plugin_list_path: Path) -> dict:
        """Learn from plugin inventory.
        
        Args:
            plugin_list_path: Path to plugin list file
            
        Returns:
            Learning summary
        """
        summary = {
            'plugins_analyzed': 0,
            'categories_identified': []
        }
        
        if not plugin_list_path.exists():
            return summary
        
        # Read plugin list
        try:
            import pandas as pd
            plugins_df = pd.read_excel(plugin_list_path)
            
            # Learn from plugin categories
            if 'Category' in plugins_df.columns:
                categories = plugins_df['Category'].value_counts()
                
                for category, count in categories.items():
                    if count >= 3:  # Significant category
                        strength = min(0.3, count * 0.05)
                        self.context.update_preference(
                            'favorite_tools',
                            category,
                            strength=strength,
                            source='plugin_inventory'
                        )
                        summary['categories_identified'].append(category)
            
            # Learn from individual plugins
            if 'Plugin' in plugins_df.columns:
                for plugin_name in plugins_df['Plugin'].head(20):  # Top 20
                    self.context.update_preference(
                        'favorite_tools',
                        plugin_name,
                        strength=0.1,
                        source='plugin_inventory'
                    )
            
            summary['plugins_analyzed'] = len(plugins_df)
        
        except Exception as e:
            print(f"Warning: Could not read plugin inventory: {e}")
        
        return summary
    
    def learn_from_interaction(
        self,
        interaction_type: str,
        content: dict
    ):
        """Learn from a user interaction.
        
        Args:
            interaction_type: Type of interaction (question, feedback, command)
            content: Interaction content
        """
        self.context.total_interactions += 1
        
        if interaction_type == "song_mention":
            # User mentioned a song they like
            if 'title' in content and 'artist' in content:
                self.context_manager.add_song_feedback(
                    song_title=content['title'],
                    artist=content['artist'],
                    what_they_like=content.get('likes', []),
                    tags=content.get('tags', [])
                )
        
        elif interaction_type == "technique_interest":
            # User asked about or expressed interest in a technique
            technique = content.get('technique', '')
            if technique:
                self.context.update_preference(
                    'production_techniques',
                    technique,
                    strength=0.1,
                    source='interaction'
                )
        
        elif interaction_type == "tool_preference":
            # User expressed preference for a tool
            tool = content.get('tool', '')
            if tool:
                self.context.update_preference(
                    'favorite_tools',
                    tool,
                    strength=0.15,
                    source='interaction'
                )
        
        elif interaction_type == "genre_preference":
            # User expressed genre preference
            genre = content.get('genre', '')
            if genre:
                self.context.update_preference(
                    'genre_preferences',
                    genre,
                    strength=0.2,
                    source='interaction'
                )
        
        self.context_manager.save()
    
    def learn_from_library_metadata(self, library_path: Path) -> dict:
        """Learn from music library metadata.
        
        Integrates with flyover-music-intelligence if available.
        
        Args:
            library_path: Path to music library
            
        Returns:
            Learning summary
        """
        summary = {
            'tracks_analyzed': 0,
            'genres_discovered': set(),
            'moods_discovered': set()
        }
        
        try:
            # Try to import music intelligence
            from flyover_music_intelligence.library import Catalog
            
            # Open catalog
            catalog = Catalog()
            tracks = catalog.search(limit=1000)
            
            # Learn from tracks
            learning = self.context_manager.learn_from_library(tracks)
            
            summary.update(learning)
        
        except ImportError:
            # Fallback: scan library files directly
            if library_path.exists():
                audio_extensions = {'.mp3', '.wav', '.flac', '.m4a', '.aiff', '.ogg'}
                
                for audio_file in library_path.rglob('*'):
                    if audio_file.suffix.lower() in audio_extensions:
                        summary['tracks_analyzed'] += 1
                        
                        # Infer from directory structure
                        # e.g., /Music/House/Track.mp3 -> learn "House"
                        parts = audio_file.parts
                        if len(parts) >= 3:
                            potential_genre = parts[-2]
                            
                            # Check if it looks like a genre
                            if potential_genre[0].isupper() and len(potential_genre) > 3:
                                self.context.update_preference(
                                    'genre_preferences',
                                    potential_genre,
                                    strength=0.03,
                                    source='library_scan',
                                    example=audio_file.name
                                )
                                summary['genres_discovered'].add(potential_genre)
        
        return summary
    
    def analyze_workflow_patterns(self, projects_dir: Path) -> dict:
        """Analyze workflow patterns from projects.
        
        Args:
            projects_dir: Projects directory
            
        Returns:
            Workflow insights
        """
        patterns = {
            'uses_stems': 0,
            'uses_midi': 0,
            'uses_guitar_pro': 0,
            'uses_version_control': 0,
            'project_count': 0
        }
        
        if not projects_dir.exists():
            return patterns
        
        for project_path in projects_dir.iterdir():
            if not project_path.is_dir() or project_path.name.startswith('.'):
                continue
            
            patterns['project_count'] += 1
            
            if (project_path / "stems").exists():
                patterns['uses_stems'] += 1
            
            if any(project_path.glob("*.mid")) or (project_path / "MIDI").exists():
                patterns['uses_midi'] += 1
            
            if any(project_path.glob("*.gp*")):
                patterns['uses_guitar_pro'] += 1
            
            if (project_path / ".git").exists():
                patterns['uses_version_control'] += 1
        
        # Learn from patterns
        if patterns['uses_stems'] > patterns['project_count'] * 0.5:
            self.context.update_preference(
                'production_techniques',
                'Stem-based production workflow',
                strength=0.3,
                source='workflow_analysis'
            )
            self.context.update_preference(
                'identified_strengths',
                'Organized stem management',
                strength=0.2,
                source='workflow_analysis'
            )
        
        if patterns['uses_midi'] > patterns['project_count'] * 0.3:
            self.context.update_preference(
                'production_techniques',
                'MIDI sequencing',
                strength=0.3,
                source='workflow_analysis'
            )
        
        if patterns['uses_guitar_pro'] > 0:
            self.context.update_preference(
                'instrumentation',
                'Guitar/Bass',
                strength=0.3,
                source='workflow_analysis'
            )
            self.context.update_preference(
                'production_techniques',
                'Tab notation and arrangement',
                strength=0.2,
                source='workflow_analysis'
            )
        
        self.context_manager.save()
        
        return patterns
    
    def generate_personalized_suggestions(self) -> dict:
        """Generate personalized suggestions based on learned context.
        
        Returns:
            Suggestions dict
        """
        suggestions = {
            'next_projects': [],
            'learning_recommendations': [],
            'collaboration_ideas': [],
            'plugin_suggestions': [],
            'technique_recommendations': []
        }
        
        # Get top preferences
        top_genres = self.context.get_top_preferences('genre_preferences', 3)
        top_techniques = self.context.get_top_preferences('production_techniques', 3)
        strengths = self.context.get_top_preferences('identified_strengths', 2)
        growth_areas = self.context.get_top_preferences('areas_for_growth', 2)
        
        # Suggest projects based on genres
        for genre_pref in top_genres:
            suggestions['next_projects'].append(
                f"Create a {genre_pref.value} track exploring {top_techniques[0].value if top_techniques else 'new techniques'}"
            )
        
        # Suggest learning based on growth areas
        for growth_area in growth_areas:
            suggestions['learning_recommendations'].append(
                f"Focus on improving: {growth_area.value}"
            )
        
        # Suggest collaborations based on strengths
        for strength in strengths:
            suggestions['collaboration_ideas'].append(
                f"Collaborate with someone who complements your {strength.value}"
            )
        
        # Suggest techniques to try
        if top_genres:
            genre = top_genres[0].value
            if 'House' in genre or 'Techno' in genre:
                suggestions['technique_recommendations'].extend([
                    'Sidechain compression for pumping effect',
                    'Layered percussion with subtle variations',
                    'Filter automation for build-ups'
                ])
            elif 'Ambient' in genre:
                suggestions['technique_recommendations'].extend([
                    'Granular synthesis for textures',
                    'Long reverb tails for space',
                    'Subtle modulation on pads'
                ])
        
        return suggestions
    
    def export_learning_report(self, output_path: Path):
        """Export comprehensive learning report.
        
        Args:
            output_path: Path for report file
        """
        report_lines = []
        
        report_lines.append("=== Artist Context Learning Report ===\n")
        report_lines.append(f"Generated: {datetime.now().isoformat()}\n")
        report_lines.append(f"Artist: {self.context.artist_name}\n")
        report_lines.append(f"Confidence Level: {self.context.confidence_level:.1%}\n")
        report_lines.append("\n")
        
        # Musical Preferences
        report_lines.append("## Musical Preferences\n")
        
        report_lines.append("### Top Genres:\n")
        for pref in self.context.get_top_preferences('genre_preferences', 10):
            report_lines.append(f"- {pref.value} (confidence: {pref.score:.2f})\n")
            if pref.examples:
                report_lines.append(f"  Examples: {', '.join(pref.examples[:3])}\n")
        
        report_lines.append("\n### Top Moods:\n")
        for pref in self.context.get_top_preferences('mood_preferences', 10):
            report_lines.append(f"- {pref.value} (confidence: {pref.score:.2f})\n")
        
        # Production
        report_lines.append("\n## Production Style\n")
        
        report_lines.append("### Favorite Techniques:\n")
        for pref in self.context.get_top_preferences('production_techniques', 10):
            report_lines.append(f"- {pref.value} (confidence: {pref.score:.2f})\n")
        
        report_lines.append("\n### Favorite Tools:\n")
        for pref in self.context.get_top_preferences('favorite_tools', 10):
            report_lines.append(f"- {pref.value} (confidence: {pref.score:.2f})\n")
        
        # Strengths & Growth
        report_lines.append("\n## Creative Profile\n")
        
        report_lines.append("### Identified Strengths:\n")
        for pref in self.context.get_top_preferences('identified_strengths', 5):
            report_lines.append(f"- {pref.value} (confidence: {pref.score:.2f})\n")
        
        report_lines.append("\n### Areas for Growth:\n")
        for pref in self.context.get_top_preferences('areas_for_growth', 5):
            report_lines.append(f"- {pref.value} (confidence: {pref.score:.2f})\n")
        
        # Song Analyses
        report_lines.append(f"\n## Song Analyses ({len(self.context.song_analyses)})\n")
        for analysis in self.context.song_analyses[-5:]:  # Last 5
            report_lines.append(f"\n### {analysis.song_title} - {analysis.artist}\n")
            report_lines.append("What they like:\n")
            for like in analysis.what_they_like:
                report_lines.append(f"- {like}\n")
        
        # Creative Goals
        report_lines.append(f"\n## Creative Goals ({len(self.context.creative_goals)})\n")
        for goal in self.context.creative_goals:
            report_lines.append(f"\n### {goal.goal}\n")
            report_lines.append(f"Category: {goal.category}, Priority: {goal.priority}\n")
            if goal.progress:
                report_lines.append(f"Progress: {', '.join(goal.progress)}\n")
        
        # Write report
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, 'w') as f:
            f.writelines(report_lines)


def initialize_context_learning(fs_root: Path) -> FSContextLearner:
    """Initialize context learning from FS-OS.
    
    Args:
        fs_root: Root of FS-OS workspace
        
    Returns:
        Initialized learner
    """
    # Create or load context
    context_file = fs_root / "Cursor Docs" / "context" / "artist-context.json"
    manager = ArtistContextManager(context_file)
    
    # Create learner
    learner = FSContextLearner(manager)
    
    # Run initial learning
    print("Initializing artist context learning...")
    
    # Learn from projects
    projects_dir = fs_root / "Projects"
    if projects_dir.exists():
        summary = learner.learn_from_projects_dir(projects_dir)
        print(f"  Analyzed {summary['projects_analyzed']} projects")
    
    # Learn from plugin inventory
    plugin_list = fs_root / "FS-Plugin-List" / "FS-Plugin-List.xlsx"
    if plugin_list.exists():
        summary = learner.learn_from_plugin_inventory(plugin_list)
        print(f"  Analyzed {summary['plugins_analyzed']} plugins")
    
    # Analyze workflow patterns
    if projects_dir.exists():
        patterns = learner.analyze_workflow_patterns(projects_dir)
        print(f"  Analyzed workflow patterns across {patterns['project_count']} projects")
    
    print(f"Context confidence: {manager.context.confidence_level:.1%}")
    
    return learner
