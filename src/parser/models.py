"""
Data models for F2 - Parser Markdown Básico
Defines the data structures used throughout the parsing pipeline
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Union
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class SlideType(Enum):
    """Types of slides that can be generated"""
    TITULO = "titulo"
    CONTEUDO = "conteudo"
    REFERENCIAS = "referencias"
    SEPARADOR = "separador"

class SuggestionType(Enum):
    """Types of LLM suggestions"""
    SPLIT = "split"
    REORGANIZE = "reorganize" 
    SIMPLIFY = "simplify"
    MERGE = "merge"

@dataclass
class ImagePlaceholder:
    """Represents an image placeholder in the markdown"""
    description: str
    alt_text: str = ""
    suggested_width: int = 600
    suggested_height: int = 338
    position: str = "center"  # center, left, right
    
    def __post_init__(self):
        # Ensure 16:9 aspect ratio
        if self.suggested_width and not self.suggested_height:
            self.suggested_height = int(self.suggested_width * 9 / 16)

@dataclass
class ProcessedSlide:
    """Represents a processed slide with all metadata"""
    id: str
    title: str
    content: List[str]
    slide_type: SlideType
    source_section: str
    llm_optimized: bool = False
    images: List[ImagePlaceholder] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.id:
            import uuid
            self.id = str(uuid.uuid4())[:8]

@dataclass
class Reference:
    """Represents a bibliographic reference"""
    id: str
    original_text: str
    vancouver_format: str = ""
    pmid: Optional[str] = None
    pmid_link: Optional[str] = None
    doi: Optional[str] = None
    ref_type: str = "journal"  # journal, book, conference, other
    
    def __post_init__(self):
        if not self.id:
            import uuid
            self.id = str(uuid.uuid4())[:8]
        
        # Generate PMID link if PMID exists
        if self.pmid and not self.pmid_link:
            self.pmid_link = f"https://pubmed.ncbi.nlm.nih.gov/{self.pmid}/"

@dataclass
class LLMSuggestion:
    """Represents a suggestion from the LLM analysis"""
    section_id: str
    suggestion_type: SuggestionType
    description: str
    original_content: str
    suggested_structure: List[Dict[str, Any]]
    confidence: float
    reason: str = ""
    
    def is_high_confidence(self) -> bool:
        """Check if suggestion has high confidence (>0.8)"""
        return self.confidence > 0.8

@dataclass
class LLMAnalysis:
    """Result of LLM analysis for a section"""
    section_id: str
    original_content: str
    suggestions: List[LLMSuggestion] = field(default_factory=list)
    processing_time: float = 0.0
    tokens_used: int = 0
    success: bool = True
    error_message: str = ""
    
    def get_best_suggestion(self) -> Optional[LLMSuggestion]:
        """Get the highest confidence suggestion"""
        if not self.suggestions:
            return None
        return max(self.suggestions, key=lambda s: s.confidence)

@dataclass
class ParserInput:
    """Input configuration for the parser"""
    markdown_content: str
    template_type: str = "medico"  # medico or leigo
    gemini_api_key: str = ""
    processing_options: Dict[str, Any] = field(default_factory=lambda: {
        "enable_llm_analysis": False,
        "auto_approve_simple_suggestions": False,
        "fallback_on_error": True,
        "max_slides_per_section": 5
    })

@dataclass
class ProcessingMetadata:
    """Metadata about the processing operation"""
    total_slides: int
    llm_optimizations: int
    processing_time: float
    fallback_used: bool
    gemini_tokens_used: int
    sections_processed: int
    errors_encountered: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)

@dataclass
class ParserOutput:
    """Final output of the parser"""
    slides: List[ProcessedSlide]
    references: List[Reference] = field(default_factory=list)
    metadata: ProcessingMetadata = None
    success: bool = True
    error_message: str = ""
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = ProcessingMetadata(
                total_slides=len(self.slides),
                llm_optimizations=sum(1 for s in self.slides if s.llm_optimized),
                processing_time=0.0,
                fallback_used=False,
                gemini_tokens_used=0,
                sections_processed=0
            )
    
    def get_slide_by_type(self, slide_type: SlideType) -> List[ProcessedSlide]:
        """Get all slides of a specific type"""
        return [slide for slide in self.slides if slide.slide_type == slide_type]
    
    def get_content_slides(self) -> List[ProcessedSlide]:
        """Get only content slides (excluding title and references)"""
        return [slide for slide in self.slides 
                if slide.slide_type == SlideType.CONTEUDO]
    
    def get_total_content_slides(self) -> int:
        """Get count of content slides only"""
        return len(self.get_content_slides())

@dataclass
class SectionInfo:
    """Information about a markdown section"""
    title: str
    level: int  # Header level (1, 2, 3, etc.)
    content: str
    line_start: int
    line_end: int
    subsections: List['SectionInfo'] = field(default_factory=list)
    images: List[ImagePlaceholder] = field(default_factory=list)
    separators: List[int] = field(default_factory=list)  # Line numbers of --- separators
    
    def get_estimated_slides(self) -> int:
        """Estimate slides needed for this section"""
        # Base slide for the section header
        slides = 1
        
        # Add slides for explicit separators
        slides += len(self.separators)
        
        # Estimate from content density
        lines = self.content.split('\n')
        bullet_lines = [line for line in lines if line.strip().startswith(('-', '*', '+'))]
        
        # Rough heuristic: 7 bullets per slide
        if bullet_lines:
            slides += max(1, len(bullet_lines) // 7)
        
        # Add slides for subsections
        for subsection in self.subsections:
            slides += subsection.get_estimated_slides()
        
        return slides

# Validation models
@dataclass
class ValidationError:
    """Represents a validation error"""
    message: str
    line_number: Optional[int] = None
    section: Optional[str] = None
    severity: str = "error"  # error, warning, info

@dataclass 
class ValidationResult:
    """Extended validation result for F2 compatibility"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    estimated_slides: int
    sections_found: List[str]
    has_required_sections: bool
    
    # Additional F2-specific fields
    parsed_sections: List[SectionInfo] = field(default_factory=list)
    images_found: List[ImagePlaceholder] = field(default_factory=list)
    references_found: List[str] = field(default_factory=list)
    separators_count: int = 0
    
    def get_section_by_name(self, name: str) -> Optional[SectionInfo]:
        """Find section by name (case-insensitive partial match)"""
        name_lower = name.lower()
        for section in self.parsed_sections:
            if name_lower in section.title.lower():
                return section
        return None