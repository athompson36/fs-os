# Artist Context System

AI-powered system that continuously learns the artist's sensibilities, preferences, and creative patterns through FS-OS data and interactions.

## Overview

Similar to streaming platform algorithms (Spotify, Apple Music), this system builds a comprehensive profile that understands:
- Musical preferences (genres, moods, vibes)
- Production style and techniques
- Songwriting patterns
- Creative goals and aspirations
- Strengths and weaknesses
- **What you like about specific songs and why**

## Key Features

### Continuous Learning
- Learns from music library metadata
- Analyzes project structures and patterns
- Tracks plugin usage and preferences
- Monitors user interactions
- Updates confidence scores over time

### Deep Song Analysis
- Captures what you love about specific tracks
- Records technical elements that catch your attention
- Tracks emotional responses
- Links inspiration to your own creative goals

### Interactive Questionnaire
- Optional onboarding questionnaire
- Deep-dive into preferences and goals
- Specific song analysis questions
- Growth areas and aspirations

### Confidence Scoring
- Similar to ML training confidence
- Increases with more data and interactions
- Weighted by data source quality
- Shows learning progress

## Components

### artist_context_system.py
Core context system with data models:
- `ArtistContext` - Main profile with all preferences
- `PreferenceScore` - Individual preference with confidence
- `SongAnalysis` - What artist likes about a song
- `ProjectInsight` - Patterns learned from projects
- `CreativeGoal` - Aspirations and goals
- `ArtistContextManager` - Manages saving/loading/learning

### questionnaire.py
Interactive questionnaire system:
- Full questionnaire (20+ questions)
- Quick questionnaire (5 essential questions)
- Song-specific deep dives
- Free-form and multiple-choice questions

### context_learner.py
Automated learning from FS-OS:
- Scans music library for patterns
- Analyzes project structures
- Parses plugin inventories
- Tracks workflow preferences
- Generates personalized suggestions

## Usage

### Initialize System

```python
from pathlib import Path
from artist_context import initialize_context_learning

# Initialize from FS-OS root
fs_root = Path("/workspace")
learner = initialize_context_learning(fs_root)

# Context is automatically saved to:
# Cursor Docs/context/artist-context.json
```

### Run Questionnaire

```python
from artist_context import ArtistQuestionnaire

questionnaire = ArtistQuestionnaire()
learner_summary = questionnaire.conduct_questionnaire(
    context=learner.context
)

# Or use quick version
from artist_context import create_quick_questionnaire
quick_questions = create_quick_questionnaire()
```

### Add Song Feedback

```python
# When you love a song, record what you love about it
learner.context_manager.add_song_feedback(
    song_title="Midnight City",
    artist="M83",
    what_they_like=[
        "The driving synth arpeggio that builds tension",
        "How the saxophone break changes the energy",
        "The massive reverb creating space",
        "The nostalgic 80s vibe mixed with modern production"
    ],
    tags=["Synth Pop", "Energetic", "Nostalgic"],
    technical_elements=[
        "Layered synth arpeggios",
        "Sidechain compression on synths",
        "Long reverb tails",
        "Dynamic contrast"
    ],
    emotional_response=["Uplifting", "Nostalgic", "Euphoric"]
)
```

### Track Interactions

```python
# Log when you express interest in something
learner.learn_from_interaction(
    interaction_type="technique_interest",
    content={'technique': 'Granular synthesis'}
)

learner.learn_from_interaction(
    interaction_type="genre_preference",
    content={'genre': 'Progressive House'}
)

learner.learn_from_interaction(
    interaction_type="tool_preference",
    content={'tool': 'Serum'}
)
```

### Get Personalized Suggestions

```python
suggestions = learner.generate_personalized_suggestions()

print("Next Projects:", suggestions['next_projects'])
print("Learning Recommendations:", suggestions['learning_recommendations'])
print("Technique Recommendations:", suggestions['technique_recommendations'])
```

### View Profile Summary

```python
profile = learner.context.get_profile_summary()

print(f"Confidence: {profile['confidence_level']}")
print(f"Top Genres: {profile['top_genres']}")
print(f"Top Moods: {profile['top_moods']}")
print(f"Key Strengths: {profile['key_strengths']}")
print(f"Growth Areas: {profile['growth_areas']}")
```

### Export Learning Report

```python
learner.export_learning_report(
    Path("Cursor Docs/inventories/artist-context-report.md")
)
```

## Context File Structure

```json
{
  "artist_name": "Artist",
  "genre_preferences": {
    "House": {
      "value": "House",
      "score": 0.85,
      "sources": ["library_analysis", "questionnaire", "song_analysis"],
      "last_reinforced": "2024-01-01T12:00:00",
      "examples": ["Track Name - Artist"]
    }
  },
  "song_analyses": [
    {
      "song_title": "Midnight City",
      "artist": "M83",
      "what_they_like": ["The driving synth arpeggio..."],
      "tags": ["Synth Pop", "Energetic"],
      "technical_elements": ["Layered synth arpeggios"],
      "emotional_response": ["Uplifting", "Nostalgic"]
    }
  ],
  "creative_goals": [
    {
      "goal": "Master sidechain compression",
      "category": "technical",
      "priority": "high",
      "progress": ["Learned basics", "Applied to 3 tracks"]
    }
  ],
  "confidence_level": 0.65,
  "total_interactions": 47
}
```

## Learning Sources & Weights

The system learns from multiple sources with different confidence weights:

1. **Questionnaire** (30% boost) - Explicit preferences
2. **Song Analysis** (15% per song) - What you love about tracks
3. **Project Analysis** (20% per project) - Your creative patterns
4. **Library Metadata** (5% per track) - Implicit preferences
5. **Interactions** (10% per interaction) - Ongoing preferences
6. **Plugin Usage** (10% per category) - Tool preferences

## Confidence Calculation

Overall confidence is calculated from:
- **Interactions** (up to 30%): Engagement level
- **Song Analyses** (up to 20%): Deep understanding
- **Project Insights** (up to 20%): Work patterns
- **Questionnaire** (20%): Baseline knowledge
- **Preference Diversity** (up to 10%): Breadth of understanding

## Data Model

### PreferenceScore
Each preference has:
- `value`: The preference (e.g., "House")
- `score`: Confidence (0.0-1.0)
- `sources`: Where learned from
- `last_reinforced`: Recent activity
- `examples`: Reference tracks/projects

### SongAnalysis
For each analyzed song:
- What you specifically love
- Technical elements that stand out
- Emotional response
- How it inspires your work

### ProjectInsight
From each project:
- Discovered patterns
- Techniques used
- Themes explored
- Strengths demonstrated
- Areas for growth

### CreativeGoal
Your aspirations:
- Goal description
- Category (technical/creative/career/learning)
- Priority (high/medium/low)
- Progress tracking
- Milestones

## Integration

### With Music Intelligence
Automatically learns from:
- Track cataloging and metadata
- BPM, key, energy analysis
- Genre and mood tags
- Vibe classifications

### With Projects
Learns from:
- Project structure (stems, MIDI, etc.)
- Guitar Pro files → instrumentation preferences
- Directory organization → workflow patterns
- File naming → organizational style

### With Plugin Inventory
Learns from:
- Plugin categories (synths, effects, etc.)
- Frequently used plugins
- Production tool preferences

## Questionnaire Questions

### Musical Preferences
- Top 3-5 favorite genres and why
- Moods and feelings you gravitate toward
- Vibes that resonate with you

### Song Analysis
- Name songs you love
- What specifically do you love about them?
- Production elements that catch your attention
- Arrangement choices that work
- Emotional responses

### Production & Technical
- Favorite production elements
- Tools and plugins you prefer
- Techniques you want to master

### Creative Goals
- Your creative vision
- Top 3 artistic goals
- Inspiration sources

### Strengths & Growth
- What you're best at musically
- Areas you want to improve
- Creative process challenges

### Songwriting
- Lyrical themes you explore
- Song structure preferences
- Instrumentation choices

### Workflow
- How you start tracks
- Finish rate and blockers
- Preferred creative process

## Example Workflow

```python
# 1. Initialize on first use
learner = initialize_context_learning(Path("/workspace"))

# 2. Run questionnaire
questionnaire = ArtistQuestionnaire()
questionnaire.conduct_questionnaire(learner.context)

# 3. Continuous learning from projects
learner.learn_from_projects_dir(Path("/workspace/Projects"))

# 4. Add song analyses as you discover music
learner.context_manager.add_song_feedback(
    song_title="Your favorite track",
    artist="Artist name",
    what_they_like=["Specific elements you love"],
    technical_elements=["Production techniques"],
    emotional_response=["How it makes you feel"]
)

# 5. Track interactions
# (Automated by Cursor agent during conversations)

# 6. Get personalized suggestions
suggestions = learner.generate_personalized_suggestions()

# 7. Export reports
learner.export_learning_report(
    Path("Cursor Docs/inventories/artist-context-report.md")
)

# 8. View summary
print(learner.context_manager.get_summary())
```

## Continuous Evolution

The context continuously evolves:
- Preferences strengthen with reinforcement
- Scores decay if not reinforced over time
- New patterns emerge from projects
- Goals progress and update
- Confidence increases with data

## Privacy

All context data:
- Stored locally in FS-OS
- Never leaves your workspace
- Fully under your control
- Can be edited/deleted anytime

## Future Enhancements

- ML-based preference prediction
- Automatic song similarity detection
- Collaboration compatibility matching
- Creative block prediction
- Session energy tracking
- Genre crossover suggestions

## Related Files

- `Cursor Docs/context/artist-context.json` - Main context file
- `Cursor Docs/inventories/artist-context-report.md` - Learning reports
- `Projects/` - Analyzed for patterns
- `FS-Plugin-List/` - Plugin preference data
