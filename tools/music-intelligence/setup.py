"""Setup script for Flyover Music Intelligence package."""
from setuptools import setup, find_packages

setup(
    name="flyover-music-intelligence",
    version="0.1.0",
    description="Local-first music library intelligence for Flyover Studio OS",
    author="Flyover Studios",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=[
        "flask>=3.0",
        "openai>=1.0",
        "anthropic>=0.30",
        "markdown>=3.5",
        "python-dotenv>=1.0",
        "mutagen>=1.47",
    ],
    extras_require={
        "audio": [
            "librosa>=0.10.2",
            "numpy>=1.26",
            "soundfile>=0.12",
        ],
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "mypy>=1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "flyover-music=flyover_music_intelligence.cli:main",
            "flyover-mapping-editor=flyover_music_intelligence.controllers.mapping_editor:start_mapping_editor",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
)
