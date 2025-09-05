"""
PPTX Generator Models for F4 - Geração PPTX
Data structures for PowerPoint generation
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Tuple
from enum import Enum
from pathlib import Path

@dataclass
class GenerationSettings:
    """Settings for PPTX generation"""
    output_path: Path
    timestamp: str
    auto_open: bool = True
    max_slides_per_file: int = 100
    filename_prefix: str = "MedFunc"
    create_backup: bool = False

@dataclass
class PlaceholderConfig:
    """Configuration for image placeholders"""
    width: float = 6.0  # inches
    height: float = 3.375  # 16:9 ratio
    border_width: int = 2
    border_color: str = "#CCCCCC"
    background_color: str = "#F0F0F0"
    text_color: str = "#666666"
    font_size: int = 14

@dataclass
class SlideDimensions:
    """Slide dimensions configuration"""
    width: float = 10.0  # inches
    height: float = 7.5   # inches (4:3 ratio)
    margin_left: float = 0.8
    margin_right: float = 0.8
    margin_top: float = 0.6
    margin_bottom: float = 0.6

@dataclass
class GeneratedFile:
    """Information about a generated PPTX file"""
    filename: str
    full_path: Path
    slide_range: Tuple[int, int]  # (start, end) slide numbers
    slide_count: int
    file_size: int = 0
    has_references: bool = False
    is_partial: bool = False
    creation_time: float = 0.0

@dataclass
class DivisionPoint:
    """Information about a slide division point"""
    slide_index: int
    reason: str  # "section_break", "content_break", "max_slides", etc.
    section_name: str = ""
    confidence: float = 1.0  # 0-1, how good this division point is

@dataclass
class GenerationProgress:
    """Progress tracking for generation"""
    current_slide: int = 0
    total_slides: int = 0
    current_file: int = 0
    total_files: int = 1
    current_phase: str = "initializing"
    estimated_time_remaining: float = 0.0
    section_name: str = ""
    
    def get_percentage(self) -> float:
        """Get overall completion percentage"""
        if self.total_slides == 0:
            return 0.0
        return (self.current_slide / self.total_slides) * 100.0

@dataclass
class GenerationError:
    """Error information during generation"""
    slide_index: int
    error_type: str
    error_message: str
    slide_title: str = ""
    recoverable: bool = True
    stack_trace: str = ""

@dataclass
class GenerationResult:
    """Result of PPTX generation process"""
    success: bool
    files: List[GeneratedFile] = field(default_factory=list)
    total_slides: int = 0
    processing_time: float = 0.0
    templates_applied: str = ""
    division_applied: bool = False
    errors: List[GenerationError] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    def get_total_files(self) -> int:
        """Get total number of files generated"""
        return len(self.files)
    
    def get_successful_files(self) -> List[GeneratedFile]:
        """Get list of successfully generated files"""
        return [f for f in self.files if not f.is_partial]
    
    def has_errors(self) -> bool:
        """Check if any errors occurred"""
        return len(self.errors) > 0
    
    def has_warnings(self) -> bool:
        """Check if any warnings occurred"""
        return len(self.warnings) > 0

class DivisionStrategy(Enum):
    """Strategies for dividing large presentations"""
    NONE = "none"  # No division
    SECTION_BASED = "section_based"  # Divide at section boundaries
    SLIDE_COUNT = "slide_count"  # Divide every N slides
    INTELLIGENT = "intelligent"  # Combine strategies for best result

class GenerationPhase(Enum):
    """Phases of PPTX generation"""
    INITIALIZING = "initializing"
    CREATING_MASTER = "creating_master"
    PROCESSING_SLIDES = "processing_slides"
    APPLYING_FORMATTING = "applying_formatting"
    HANDLING_IMAGES = "handling_images"
    PROCESSING_REFERENCES = "processing_references"
    DIVIDING_FILES = "dividing_files"
    SAVING_FILES = "saving_files"
    OPENING_FILES = "opening_files"
    COMPLETED = "completed"

@dataclass
class PPTXGenerationConfig:
    """Complete configuration for PPTX generation"""
    settings: GenerationSettings
    dimensions: SlideDimensions = field(default_factory=SlideDimensions)
    placeholder_config: PlaceholderConfig = field(default_factory=PlaceholderConfig)
    division_strategy: DivisionStrategy = DivisionStrategy.INTELLIGENT
    
    # Performance settings
    enable_threading: bool = True
    memory_limit_mb: int = 1024
    batch_size: int = 50  # slides to process at once
    
    # Features
    include_slide_numbers: bool = True
    include_footer_text: str = ""
    create_outline_slide: bool = False
    
    def validate(self) -> List[str]:
        """Validate configuration and return any issues"""
        issues = []
        
        if self.settings.max_slides_per_file < 1:
            issues.append("max_slides_per_file must be at least 1")
        
        if not self.settings.output_path.exists():
            try:
                self.settings.output_path.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                issues.append(f"Cannot create output directory: {e}")
        
        if self.placeholder_config.width <= 0 or self.placeholder_config.height <= 0:
            issues.append("Placeholder dimensions must be positive")
        
        if self.memory_limit_mb < 512:
            issues.append("Memory limit should be at least 512MB for reliable operation")
        
        return issues

# Progress callback type
from typing import Callable
ProgressCallback = Callable[[GenerationProgress], None]