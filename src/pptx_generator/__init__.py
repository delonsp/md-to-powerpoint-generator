"""
F4 - PPTX Generator Package
Complete PowerPoint generation system for MD to PPTX workflow
"""

from .main_orchestrator import PPTXOrchestrator, generate_presentation
from .pptx_generator import PPTXGenerator
from .models import (
    PPTXGenerationConfig, GenerationSettings, GenerationResult,
    GeneratedFile, GenerationProgress, DivisionStrategy
)

__version__ = "1.0.0"
__all__ = [
    "PPTXOrchestrator",
    "PPTXGenerator", 
    "generate_presentation",
    "PPTXGenerationConfig",
    "GenerationSettings",
    "GenerationResult",
    "GeneratedFile",
    "GenerationProgress",
    "DivisionStrategy"
]