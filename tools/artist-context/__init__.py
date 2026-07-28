"""Artist Context System - AI-powered learning of artist sensibilities."""

from .artist_context_system import (
    ArtistContext,
    PreferenceScore,
    SongAnalysis,
    ProjectInsight,
    CreativeGoal,
    ArtistContextManager
)

from .questionnaire import (
    ArtistQuestionnaire,
    Question,
    create_quick_questionnaire
)

from .context_learner import (
    FSContextLearner,
    initialize_context_learning
)

__all__ = [
    # Core classes
    'ArtistContext',
    'PreferenceScore',
    'SongAnalysis',
    'ProjectInsight',
    'CreativeGoal',
    'ArtistContextManager',
    
    # Questionnaire
    'ArtistQuestionnaire',
    'Question',
    'create_quick_questionnaire',
    
    # Learner
    'FSContextLearner',
    'initialize_context_learning',
]

__version__ = '1.0.0'
