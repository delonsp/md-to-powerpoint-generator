"""
Template data models for F3 - Templates Diferenciados
Defines template structures and formatted slide objects
"""

from dataclasses import dataclass, field
from typing import Dict, Any, List, Optional, Union
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class TemplateType(Enum):
    """Template types for different audiences"""
    MEDICO = "medico"
    LEIGO = "leigo"

class AlignmentType(Enum):
    """Text alignment options"""
    LEFT = "left"
    CENTER = "center"
    RIGHT = "right"

class BulletStyle(Enum):
    """Bullet point styles"""
    CIRCLE = "circle"
    SQUARE = "square"
    ICON = "icon"
    NONE = "none"

@dataclass
class ColorConfig:
    """Color configuration for templates"""
    primary: str = "#1f3a5f"
    secondary: str = "#2c3e50"
    background: str = "#ffffff"
    text: str = "#2c3e50"
    accent: str = "#3498db"
    border: str = "#bdc3c7"
    success: str = "#27ae60"
    warning: str = "#f39c12"
    error: str = "#e74c3c"
    
    def get_rgb_tuple(self, color_name: str) -> tuple:
        """Convert hex color to RGB tuple"""
        hex_color = getattr(self, color_name, "#000000")
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

@dataclass
class FontConfig:
    """Font configuration"""
    family: str = "Calibri"
    size: int = 20
    bold: bool = False
    italic: bool = False
    color: str = "#2c3e50"
    
    def get_color_rgb(self) -> tuple:
        """Get color as RGB tuple"""
        hex_color = self.color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

@dataclass
class MarginConfig:
    """Margin configuration"""
    top: int = 40
    bottom: int = 40
    left: int = 60
    right: int = 60

@dataclass
class LayoutConfig:
    """Layout configuration"""
    margins: MarginConfig = field(default_factory=MarginConfig)
    spacing: int = 12
    bullet_style: BulletStyle = BulletStyle.CIRCLE
    header_alignment: AlignmentType = AlignmentType.LEFT
    image_alignment: AlignmentType = AlignmentType.CENTER

@dataclass
class SlideLayoutConfig:
    """Configuration for specific slide layouts"""
    background_color: str = "#ffffff"
    title_position: AlignmentType = AlignmentType.CENTER
    subtitle_position: AlignmentType = AlignmentType.CENTER
    header_position: str = "top"
    content_alignment: AlignmentType = AlignmentType.LEFT
    image_max_width: int = 600
    image_max_height: int = 400
    font_size: int = 20
    line_spacing: float = 1.2

@dataclass
class SlideTitleConfig:
    """Configuration for slide title"""
    doctor_name: str = "Dr. Alain Dutra"
    specialty: str = "Urologia / Medicina Funcional"
    subtitle: str = ""

@dataclass
class TemplateConfig:
    """Complete template configuration"""
    id: str
    name: str
    description: str
    
    # Visual elements
    colors: ColorConfig = field(default_factory=ColorConfig)
    fonts: Dict[str, FontConfig] = field(default_factory=dict)
    layout: LayoutConfig = field(default_factory=LayoutConfig)
    
    # Slide configurations
    slide_title: SlideTitleConfig = field(default_factory=SlideTitleConfig)
    slide_layouts: Dict[str, SlideLayoutConfig] = field(default_factory=dict)
    
    # Common settings
    slide_dimensions: Dict[str, int] = field(default_factory=lambda: {
        "width": 1920, "height": 1080
    })
    
    def __post_init__(self):
        # Ensure required fonts exist
        default_fonts = {
            "title": FontConfig(size=28, bold=True),
            "header": FontConfig(size=24, bold=True),
            "body": FontConfig(size=20, bold=False),
            "emphasis": FontConfig(size=20, bold=True),
            "caption": FontConfig(size=14, bold=False, color="#7f8c8d")
        }
        
        for font_name, default_config in default_fonts.items():
            if font_name not in self.fonts:
                self.fonts[font_name] = default_config
        
        # Ensure required slide layouts exist
        default_layouts = {
            "title_slide": SlideLayoutConfig(),
            "content_slide": SlideLayoutConfig(),
            "image_slide": SlideLayoutConfig(),
            "references_slide": SlideLayoutConfig(font_size=16, line_spacing=1.2)
        }
        
        for layout_name, default_config in default_layouts.items():
            if layout_name not in self.slide_layouts:
                self.slide_layouts[layout_name] = default_config

@dataclass
class FormattedText:
    """Formatted text with styling information"""
    text: str
    font: FontConfig
    color: str
    alignment: AlignmentType = AlignmentType.LEFT
    spacing: int = 12
    
    def get_color_rgb(self) -> tuple:
        """Get color as RGB tuple"""
        hex_color = self.color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

@dataclass
class FormattedBullet:
    """Formatted bullet point"""
    text: str
    level: int = 0  # Indent level
    style: BulletStyle = BulletStyle.CIRCLE
    formatting: FormattedText = None
    
    def __post_init__(self):
        if self.formatting is None:
            self.formatting = FormattedText(
                text=self.text,
                font=FontConfig(),
                color="#2c3e50"
            )

@dataclass
class FormattedImage:
    """Formatted image placeholder"""
    description: str
    width: int = 600
    height: int = 338  # 16:9 aspect ratio
    alignment: AlignmentType = AlignmentType.CENTER
    border_color: str = "#bdc3c7"
    border_width: int = 2
    background_color: str = "#ecf0f1"
    placeholder_text: str = ""
    
    def __post_init__(self):
        if not self.placeholder_text:
            self.placeholder_text = f"[{self.description}]"
        
        # Ensure 16:9 aspect ratio
        if self.width and not self.height:
            self.height = int(self.width * 9 / 16)

@dataclass
class FormattedElement:
    """Generic formatted element for slides"""
    element_type: str  # text, bullet, image, separator
    content: Union[FormattedText, FormattedBullet, FormattedImage, str]
    position: Dict[str, Any] = field(default_factory=dict)
    style: Dict[str, Any] = field(default_factory=dict)

@dataclass
class FormattedSlide:
    """Complete formatted slide ready for PPTX generation"""
    id: str
    slide_type: str  # titulo, conteudo, referencias
    template: TemplateConfig
    
    # Content elements
    title: Optional[FormattedText] = None
    subtitle: Optional[FormattedText] = None
    content: List[FormattedElement] = field(default_factory=list)
    
    # Layout and styling
    background: ColorConfig = None
    layout: LayoutConfig = None
    
    # Metadata
    source_section: str = ""
    llm_optimized: bool = False
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def __post_init__(self):
        if self.background is None:
            self.background = self.template.colors
        if self.layout is None:
            self.layout = self.template.layout

@dataclass
class TemplateApplication:
    """Result of applying template to slides"""
    formatted_slides: List[FormattedSlide]
    template_used: TemplateConfig
    processing_notes: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    
    def get_slide_count(self) -> int:
        """Get total number of slides"""
        return len(self.formatted_slides)
    
    def get_slides_by_type(self, slide_type: str) -> List[FormattedSlide]:
        """Get slides of specific type"""
        return [slide for slide in self.formatted_slides if slide.slide_type == slide_type]

# Validation models
@dataclass
class TemplateValidationError:
    """Template validation error"""
    field: str
    message: str
    severity: str = "error"  # error, warning, info

@dataclass
class TemplateValidationResult:
    """Result of template validation"""
    is_valid: bool
    errors: List[TemplateValidationError] = field(default_factory=list)
    warnings: List[TemplateValidationError] = field(default_factory=list)
    
    def add_error(self, field: str, message: str):
        """Add validation error"""
        self.errors.append(TemplateValidationError(field, message, "error"))
        self.is_valid = False
    
    def add_warning(self, field: str, message: str):
        """Add validation warning"""
        self.warnings.append(TemplateValidationError(field, message, "warning"))

# Template application context
@dataclass
class TemplateContext:
    """Context for template application"""
    template_type: TemplateType
    presentation_title: str = ""
    presentation_date: str = ""
    presentation_event: str = ""
    custom_subtitle: str = ""
    
    def get_title_slide_content(self) -> Dict[str, str]:
        """Get content for title slide"""
        return {
            "title": self.presentation_title or "Apresentação Médica",
            "subtitle": self.custom_subtitle,
            "date": self.presentation_date,
            "event": self.presentation_event
        }