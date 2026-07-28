"""Duplicate detection and management."""
from .detector import (
    DuplicateMatch,
    ExactDuplicateDetector,
    NearDuplicateDetector,
    ProjectFamilyDetector,
    DuplicateDetectionService
)

__all__ = [
    'DuplicateMatch',
    'ExactDuplicateDetector',
    'NearDuplicateDetector',
    'ProjectFamilyDetector',
    'DuplicateDetectionService',
]
