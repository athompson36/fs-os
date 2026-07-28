# Artist Context Integration with Cursor AI

This document describes how the Artist Context System integrates with Cursor's AI chat to provide personalized, context-aware assistance.

## Overview

The Artist Context System maintains a growing profile of the artist's sensibilities that the Cursor AI agent can use to provide highly personalized recommendations and assistance.

## Integration Points

### 1. Context File Location

The artist context is stored at:
```
Cursor Docs/context/artist-context.json
```

This file is automatically loaded by the AI agent on startup and referenced during conversations.

### 2. Automatic Learning

The system automatically learns from:
- **Projects directory**: Patterns, techniques, workflows
- **Music library**: Genre, mood, vibe preferences
- **Plugin inventory**: Tool preferences
- **Interactions**: Ongoing conversations with AI

### 3. AI Agent Capabilities

With artist context, the AI can:

#### Personalized Recommendations
- Suggest next tracks based on your style
- Recommend production techniques you'll enjoy
- Propose collaborations that fit your strengths

#### Context-Aware Assistance
- Reference your favorite tools in explanations
- Use your preferred genres in examples
- Align suggestions with your creative goals

#### Progress Tracking
- Monitor growth in identified areas
- Celebrate milestone achievements
- Suggest next learning steps

#### Song Analysis
- Help articulate what you love about tracks
- Connect songs to your creative goals
- Find similar production techniques in your work

## Usage in Conversations

### Ask About Your Profile

```
"What do you know about my musical preferences?"
"What are my creative goals?"
"What techniques should I learn next?"
"Show me my artist profile summary"
```

### Add Song Analysis

```
"I love the track 'Midnight City' by M83 because of the driving synth arpeggio 
and how the saxophone break changes the energy"
```

The AI will:
1. Create a SongAnalysis entry
2. Learn from the technical elements
3. Update genre/mood preferences
4. Connect to your creative goals

### Get Personalized Suggestions

```
"What should I work on next?"
"Suggest a project idea for me"
"What techniques fit my style?"
"Recommend plugins I might like"
```

The AI uses your context to provide targeted suggestions.

### Track Progress

```
"I finished learning sidechain compression"
"I created a Progressive House track"
"I'm struggling with mixing bass"
```

The AI updates your context:
- Progress on goals
- New project insights
- Areas needing attention

## Questionnaire Flow

### First-Time Setup

When first interacting, the AI may offer:

```
"I'd like to learn more about your musical sensibilities. 
Would you like to complete a quick questionnaire? (5 questions)
Or a comprehensive one? (20+ questions)"
```

### Ongoing Learning

The AI continuously asks targeted questions:

```
"I noticed you're working on a House track. What specific elements 
of House music do you enjoy?"

"You mentioned loving this track - what about the production 
stands out to you?"
```

## Context-Aware Responses

### Before Context (Generic)
```
User: "Help me with sidechain compression"
AI: "Sidechain compression is a technique where..."
```

### After Context (Personalized)
```
User: "Help me with sidechain compression"
AI: "For your House productions, sidechain compression will give you 
that pumping effect you hear in tracks like [referenced songs you love]. 
In Serum [your favorite synth], you can..."
```

## Privacy & Control

### View Your Context
```
"Show me what you've learned about me"
"What's in my artist context?"
"Display my preference scores"
```

### Edit Your Context
```
"Actually, I don't like that genre anymore"
"Update my goal to [new goal]"
"Remove [preference] from my profile"
```

### Reset/Clear
```
"Clear my artist context"
"Start fresh with my profile"
"Delete specific preference"
```

## Confidence Levels

The AI displays confidence in its understanding:

- **0-30%**: "I'm still learning about your preferences..."
- **30-60%**: "Based on what I've learned so far..."
- **60-85%**: "Given your style and preferences..."
- **85-100%**: "Knowing your work and creative vision..."

Low confidence triggers more questions to learn.
High confidence enables more specific, tailored advice.

## Integration Examples

### Example 1: Project Suggestions

```
User: "I want to start a new track"

AI (with context): "Based on your love of Progressive House and 
your recent work with layered synth arpeggios, I suggest:

1. Start with a driving bassline (you excel at rhythm)
2. Layer arpeggios using Serum (your go-to synth)
3. Build toward a euphoric breakdown (fits your 'Uplifting' mood preference)
4. Try that granular synthesis technique you wanted to learn

This aligns with your goal of 'mastering dynamic arrangements'."
```

### Example 2: Technique Explanation

```
User: "How do I create that M83 sound?"

AI (with context): "You analyzed 'Midnight City' and loved the 
'layered synth arpeggios' and 'long reverb tails'. Here's how 
to achieve that:

1. In Serum [your favorite], create a bright saw wave...
2. Layer 2-3 arpeggios with slight detuning...
3. Use a reverb with 4-6 second decay [you prefer 'space and reverb']...

This technique will work great in your Progressive House tracks."
```

### Example 3: Mixing Assistance

```
User: "My bass isn't sitting right"

AI (with context): "You mentioned 'big basslines' as something you 
pay attention to. Let's address this:

[Specific mixing advice tailored to House music]

This issue relates to your growth area of 'mixing low-end'. 
Would you like me to track your progress as you work through this?"
```

## Automatic Context Updates

The AI automatically updates context when you:

1. **Mention songs you love**: Creates SongAnalysis
2. **Express genre preferences**: Updates genre_preferences
3. **Ask about techniques**: Adds to production_techniques
4. **Mention tools**: Updates favorite_tools
5. **Share goals**: Creates/updates CreativeGoal
6. **Discuss challenges**: Updates areas_for_growth
7. **Show completed work**: Updates identified_strengths

## Context-Driven Features

### Smart Project Templates

AI generates project templates based on:
- Your favorite tools and plugins
- Your typical workflow patterns
- Your genre preferences
- Your current goals

### Personalized Learning Path

AI creates learning roadmaps:
- Build on your strengths
- Address your growth areas
- Align with your creative goals
- Use your preferred learning style

### Collaboration Matching

AI suggests collaborators who:
- Complement your strengths
- Work in compatible genres
- Use compatible tools
- Share creative goals

## Best Practices

### Be Specific
Instead of: "I like House music"
Better: "I love the driving energy of Tech House, especially how the 
percussion builds tension and the filtering creates movement"

### Explain Why
Instead of: "This song is great"
Better: "This song is great because the sidechain compression creates 
a pumping rhythm that drives the track forward"

### Track Progress
Regularly update:
- Completed goals
- New techniques learned
- Projects finished
- Challenges overcome

### Review Context
Periodically:
- Check what the AI has learned
- Correct any misunderstandings
- Update outdated preferences
- Add new goals

## Technical Implementation

### Context Loading
```python
# AI agent loads context on startup
from pathlib import Path
from artist_context import ArtistContextManager

context_file = Path("Cursor Docs/context/artist-context.json")
context_manager = ArtistContextManager(context_file)

# Context available throughout conversation
artist_profile = context_manager.context.get_profile_summary()
```

### Interaction Logging
```python
# AI logs interactions
from artist_context import FSContextLearner

learner = FSContextLearner(context_manager)

# When user mentions technique
learner.learn_from_interaction(
    interaction_type="technique_interest",
    content={'technique': 'Granular synthesis'}
)

# When user expresses genre preference
learner.learn_from_interaction(
    interaction_type="genre_preference",
    content={'genre': 'Progressive House'}
)
```

### Suggestion Generation
```python
# AI generates personalized suggestions
suggestions = learner.generate_personalized_suggestions()

# Use in responses
response = f"Based on your preferences, I suggest: {suggestions['next_projects'][0]}"
```

## Future Enhancements

- Voice tone adaptation based on preferences
- Automatic genre detection from conversation
- Collaborative filtering with similar artists
- Predictive assistance (anticipate needs)
- Session flow optimization
- Creative block intervention

## Summary

The Artist Context System transforms the Cursor AI from a generic assistant into a personalized creative partner that:
- Understands your unique style
- Learns what you love and why
- Tracks your growth and progress
- Provides tailored, relevant assistance
- Evolves with your creative journey

All while maintaining complete privacy and local control over your data.
