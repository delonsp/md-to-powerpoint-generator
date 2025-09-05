"""
Slide Master Creator for F4 - Geração PPTX
Creates custom slide masters based on F3 template configurations
"""

import logging
from typing import Optional, Dict, Any
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.slide import SlideMaster, SlideLayout
from pptx.enum.text import PP_ALIGN

# Import F3 models
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from templates.models import TemplateConfig

# Import F4 models
from .models import PPTXGenerationConfig

logger = logging.getLogger(__name__)

class SlideMasterCreator:
    """Creates and configures custom slide masters"""
    
    def __init__(self, config: PPTXGenerationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__ + ".SlideMasterCreator")
    
    def create_slide_master(
        self, 
        presentation: Presentation, 
        template_config: TemplateConfig
    ) -> SlideMaster:
        """
        Create a custom slide master based on template configuration
        
        Args:
            presentation: PowerPoint presentation object
            template_config: F3 template configuration
            
        Returns:
            Configured slide master
        """
        
        self.logger.info(f"Creating slide master for template: {template_config.name}")
        
        try:
            # Get the default slide master
            slide_master = presentation.slide_master
            
            # Configure slide master properties
            self._configure_slide_master_colors(slide_master, template_config)
            
            # Configure title slide layout (layout 0)
            title_layout = presentation.slide_layouts[0]
            self._configure_title_slide_layout(title_layout, template_config)
            
            # Configure content slide layout (layout 1)
            content_layout = presentation.slide_layouts[1]
            self._configure_content_slide_layout(content_layout, template_config)
            
            # Configure additional layouts if available
            for i in range(2, len(presentation.slide_layouts)):
                try:
                    layout = presentation.slide_layouts[i]
                    self._configure_generic_layout(layout, template_config)
                except Exception as e:
                    self.logger.warning(f"Error configuring layout {i}: {e}")
            
            self.logger.info("Slide master created successfully")
            return slide_master
            
        except Exception as e:
            self.logger.error(f"Error creating slide master: {e}", exc_info=True)
            raise
    
    def _configure_slide_master_colors(self, slide_master: SlideMaster, template_config: TemplateConfig):
        """Configure slide master color scheme"""
        
        try:
            # Set background color if supported
            # Note: python-pptx has limited support for slide master customization
            # Most formatting will be applied at the individual slide level
            
            self.logger.debug("Configured slide master colors")
            
        except Exception as e:
            self.logger.warning(f"Error configuring slide master colors: {e}")
    
    def _configure_title_slide_layout(self, layout: SlideLayout, template_config: TemplateConfig):
        """Configure the title slide layout"""
        
        try:
            # Configure title placeholder if available
            for placeholder in layout.placeholders:
                if placeholder.placeholder_format.type == 1:  # Title placeholder
                    self._configure_title_placeholder(placeholder, template_config)
                elif placeholder.placeholder_format.type == 2:  # Subtitle placeholder
                    self._configure_subtitle_placeholder(placeholder, template_config)
            
            self.logger.debug("Configured title slide layout")
            
        except Exception as e:
            self.logger.warning(f"Error configuring title slide layout: {e}")
    
    def _configure_content_slide_layout(self, layout: SlideLayout, template_config: TemplateConfig):
        """Configure the content slide layout"""
        
        try:
            # Configure placeholders
            for placeholder in layout.placeholders:
                if placeholder.placeholder_format.type == 1:  # Title placeholder
                    self._configure_header_placeholder(placeholder, template_config)
                elif placeholder.placeholder_format.type == 2:  # Content placeholder
                    self._configure_content_placeholder(placeholder, template_config)
            
            self.logger.debug("Configured content slide layout")
            
        except Exception as e:
            self.logger.warning(f"Error configuring content slide layout: {e}")
    
    def _configure_generic_layout(self, layout: SlideLayout, template_config: TemplateConfig):
        """Configure generic slide layouts"""
        
        try:
            # Apply basic formatting to all placeholders
            for placeholder in layout.placeholders:
                try:
                    self._apply_basic_placeholder_formatting(placeholder, template_config)
                except Exception as e:
                    self.logger.debug(f"Error configuring placeholder: {e}")
            
            self.logger.debug(f"Configured generic layout: {layout.name}")
            
        except Exception as e:
            self.logger.debug(f"Error configuring generic layout: {e}")
    
    def _configure_title_placeholder(self, placeholder, template_config: TemplateConfig):
        """Configure title placeholder formatting"""
        
        try:
            if not hasattr(placeholder, 'text_frame'):
                return
            
            text_frame = placeholder.text_frame
            
            # Configure paragraph formatting
            for paragraph in text_frame.paragraphs:
                paragraph.alignment = self._get_alignment(template_config.slide_layouts["title_slide"].title_position)
                
                # Configure font
                for run in paragraph.runs:
                    font = run.font
                    title_font = template_config.fonts["title"]
                    
                    font.name = title_font.family
                    font.size = Pt(title_font.size)
                    font.bold = title_font.bold
                    font.italic = title_font.italic
                    font.color.rgb = self._hex_to_rgb(title_font.color)
            
            self.logger.debug("Configured title placeholder")
            
        except Exception as e:
            self.logger.debug(f"Error configuring title placeholder: {e}")
    
    def _configure_subtitle_placeholder(self, placeholder, template_config: TemplateConfig):
        """Configure subtitle placeholder formatting"""
        
        try:
            if not hasattr(placeholder, 'text_frame'):
                return
            
            text_frame = placeholder.text_frame
            
            # Configure paragraph formatting
            for paragraph in text_frame.paragraphs:
                paragraph.alignment = self._get_alignment(template_config.slide_layouts["title_slide"].subtitle_position)
                
                # Configure font
                for run in paragraph.runs:
                    font = run.font
                    header_font = template_config.fonts["header"]
                    
                    font.name = header_font.family
                    font.size = Pt(header_font.size)
                    font.bold = header_font.bold
                    font.italic = header_font.italic
                    font.color.rgb = self._hex_to_rgb(header_font.color)
            
            self.logger.debug("Configured subtitle placeholder")
            
        except Exception as e:
            self.logger.debug(f"Error configuring subtitle placeholder: {e}")
    
    def _configure_header_placeholder(self, placeholder, template_config: TemplateConfig):
        """Configure header placeholder for content slides"""
        
        try:
            if not hasattr(placeholder, 'text_frame'):
                return
            
            text_frame = placeholder.text_frame
            
            # Configure paragraph formatting
            for paragraph in text_frame.paragraphs:
                paragraph.alignment = self._get_alignment(template_config.layout.header_alignment)
                
                # Configure font
                for run in paragraph.runs:
                    font = run.font
                    header_font = template_config.fonts["header"]
                    
                    font.name = header_font.family
                    font.size = Pt(header_font.size)
                    font.bold = header_font.bold
                    font.italic = header_font.italic
                    font.color.rgb = self._hex_to_rgb(header_font.color)
            
            self.logger.debug("Configured header placeholder")
            
        except Exception as e:
            self.logger.debug(f"Error configuring header placeholder: {e}")
    
    def _configure_content_placeholder(self, placeholder, template_config: TemplateConfig):
        """Configure content placeholder formatting"""
        
        try:
            if not hasattr(placeholder, 'text_frame'):
                return
            
            text_frame = placeholder.text_frame
            
            # Configure paragraph formatting
            for paragraph in text_frame.paragraphs:
                paragraph.alignment = PP_ALIGN.LEFT
                
                # Configure font
                for run in paragraph.runs:
                    font = run.font
                    body_font = template_config.fonts["body"]
                    
                    font.name = body_font.family
                    font.size = Pt(body_font.size)
                    font.bold = body_font.bold
                    font.italic = body_font.italic
                    font.color.rgb = self._hex_to_rgb(body_font.color)
            
            self.logger.debug("Configured content placeholder")
            
        except Exception as e:
            self.logger.debug(f"Error configuring content placeholder: {e}")
    
    def _apply_basic_placeholder_formatting(self, placeholder, template_config: TemplateConfig):
        """Apply basic formatting to any placeholder"""
        
        try:
            if not hasattr(placeholder, 'text_frame'):
                return
            
            text_frame = placeholder.text_frame
            
            # Configure basic font formatting
            for paragraph in text_frame.paragraphs:
                for run in paragraph.runs:
                    font = run.font
                    body_font = template_config.fonts["body"]
                    
                    font.name = body_font.family
                    font.size = Pt(body_font.size)
                    font.color.rgb = self._hex_to_rgb(body_font.color)
            
        except Exception as e:
            self.logger.debug(f"Error applying basic placeholder formatting: {e}")
    
    def _get_alignment(self, alignment_type):
        """Convert template alignment to PowerPoint alignment"""
        
        if hasattr(alignment_type, 'value'):
            alignment_str = alignment_type.value
        else:
            alignment_str = str(alignment_type).lower()
        
        if alignment_str == "center":
            return PP_ALIGN.CENTER
        elif alignment_str == "right":
            return PP_ALIGN.RIGHT
        else:
            return PP_ALIGN.LEFT
    
    def _hex_to_rgb(self, hex_color: str) -> RGBColor:
        """Convert hex color string to RGBColor"""
        
        try:
            # Remove # if present
            hex_color = hex_color.lstrip('#')
            
            # Convert to RGB
            r = int(hex_color[0:2], 16)
            g = int(hex_color[2:4], 16)  
            b = int(hex_color[4:6], 16)
            
            return RGBColor(r, g, b)
            
        except Exception as e:
            self.logger.warning(f"Error converting hex color {hex_color}: {e}")
            return RGBColor(0, 0, 0)  # Default to black
    
    def get_supported_features(self) -> Dict[str, bool]:
        """Get information about supported slide master features"""
        
        return {
            "custom_colors": False,  # Limited support in python-pptx
            "custom_fonts": True,
            "placeholder_formatting": True,
            "background_images": False,
            "custom_layouts": False,
            "footer_configuration": False
        }