"""
Slide Formatter for F3 - Templates Diferenciados
Handles formatting of slides with template styling
"""

import logging
import re
from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass

# Import F2 models
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from parser.models import ProcessedSlide, SlideType, ImagePlaceholder

from .models import (
    TemplateConfig, FormattedSlide, FormattedText, FormattedBullet, 
    FormattedImage, FormattedElement, AlignmentType, BulletStyle,
    TemplateApplication, TemplateContext
)

logger = logging.getLogger(__name__)

class SlideFormatter:
    """Formats slides according to template specifications"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".SlideFormatter")
    
    def apply_template_to_slides(
        self, 
        slides: List[ProcessedSlide],
        template: TemplateConfig,
        context: Optional[TemplateContext] = None
    ) -> TemplateApplication:
        """
        Apply template formatting to processed slides
        
        Args:
            slides: List of processed slides from F2
            template: Template configuration to apply
            context: Optional context for template application
            
        Returns:
            TemplateApplication with formatted slides
        """
        
        self.logger.info(f"Applying template '{template.name}' to {len(slides)} slides")
        
        formatted_slides = []
        processing_notes = []
        warnings = []
        
        try:
            for slide in slides:
                if slide.slide_type == SlideType.TITULO:
                    formatted_slide = self._format_title_slide(slide, template, context)
                elif slide.slide_type == SlideType.CONTEUDO:
                    formatted_slide = self._format_content_slide(slide, template)
                elif slide.slide_type == SlideType.REFERENCIAS:
                    formatted_slide = self._format_references_slide(slide, template)
                else:
                    # Unknown slide type - treat as content
                    formatted_slide = self._format_content_slide(slide, template)
                    warnings.append(f"Unknown slide type '{slide.slide_type}' treated as content")
                
                if formatted_slide:
                    formatted_slides.append(formatted_slide)
                    self.logger.debug(f"Formatted slide: {formatted_slide.id}")
                else:
                    warnings.append(f"Failed to format slide: {slide.id}")
            
            processing_notes.append(f"Applied template '{template.name}' to {len(formatted_slides)} slides")
            
            if warnings:
                processing_notes.append(f"Encountered {len(warnings)} warnings during formatting")
            
            self.logger.info(f"Template application completed: {len(formatted_slides)} slides formatted")
            
            return TemplateApplication(
                formatted_slides=formatted_slides,
                template_used=template,
                processing_notes=processing_notes,
                warnings=warnings
            )
            
        except Exception as e:
            self.logger.error(f"Error applying template: {e}", exc_info=True)
            return TemplateApplication(
                formatted_slides=[],
                template_used=template,
                processing_notes=[],
                warnings=[f"Template application failed: {str(e)}"]
            )
    
    def _format_title_slide(
        self, 
        slide: ProcessedSlide, 
        template: TemplateConfig,
        context: Optional[TemplateContext] = None
    ) -> Optional[FormattedSlide]:
        """Format title slide"""
        
        try:
            formatted_slide = FormattedSlide(
                id=slide.id,
                slide_type="titulo",
                template=template,
                source_section=slide.source_section,
                llm_optimized=slide.llm_optimized,
                metadata=slide.metadata
            )
            
            # Get slide layout
            title_layout = template.slide_layouts.get("title_slide")
            
            # Doctor name (main title)
            doctor_name = template.slide_title.doctor_name
            formatted_slide.title = FormattedText(
                text=doctor_name,
                font=template.fonts["title"],
                color=template.fonts["title"].color,
                alignment=title_layout.title_position if title_layout else AlignmentType.CENTER,
                spacing=template.layout.spacing
            )
            
            # Specialty (subtitle)
            specialty = template.slide_title.specialty
            if template.slide_title.subtitle:
                specialty += f"\n{template.slide_title.subtitle}"
            
            formatted_slide.subtitle = FormattedText(
                text=specialty,
                font=template.fonts["header"],
                color=template.fonts["header"].color,
                alignment=title_layout.subtitle_position if title_layout else AlignmentType.CENTER,
                spacing=template.layout.spacing
            )
            
            # Add presentation title if available in context
            if context and context.presentation_title:
                title_element = FormattedElement(
                    element_type="text",
                    content=FormattedText(
                        text=context.presentation_title,
                        font=template.fonts["body"],
                        color=template.fonts["body"].color,
                        alignment=AlignmentType.CENTER,
                        spacing=template.layout.spacing * 2
                    )
                )
                formatted_slide.content.append(title_element)
            
            # Add date/event if available
            if context and (context.presentation_date or context.presentation_event):
                date_event_text = ""
                if context.presentation_date:
                    date_event_text += context.presentation_date
                if context.presentation_event:
                    if date_event_text:
                        date_event_text += " | "
                    date_event_text += context.presentation_event
                
                if date_event_text:
                    date_element = FormattedElement(
                        element_type="text",
                        content=FormattedText(
                            text=date_event_text,
                            font=template.fonts["caption"],
                            color=template.fonts["caption"].color,
                            alignment=AlignmentType.CENTER,
                            spacing=template.layout.spacing
                        )
                    )
                    formatted_slide.content.append(date_element)
            
            return formatted_slide
            
        except Exception as e:
            self.logger.error(f"Error formatting title slide: {e}")
            return None
    
    def _format_content_slide(self, slide: ProcessedSlide, template: TemplateConfig) -> Optional[FormattedSlide]:
        """Format content slide"""
        
        try:
            formatted_slide = FormattedSlide(
                id=slide.id,
                slide_type="conteudo",
                template=template,
                source_section=slide.source_section,
                llm_optimized=slide.llm_optimized,
                metadata=slide.metadata
            )
            
            # Slide title
            formatted_slide.title = FormattedText(
                text=slide.title,
                font=template.fonts["header"],
                color=template.fonts["header"].color,
                alignment=template.layout.header_alignment,
                spacing=template.layout.spacing
            )
            
            # Process content
            for i, content_item in enumerate(slide.content):
                if isinstance(content_item, str) and content_item.strip():
                    # Text content - create bullet
                    bullet = self._create_formatted_bullet(
                        text=content_item,
                        level=0,  # Could be enhanced to detect indentation
                        template=template
                    )
                    
                    bullet_element = FormattedElement(
                        element_type="bullet",
                        content=bullet
                    )
                    formatted_slide.content.append(bullet_element)
            
            # Process images if any
            for image in slide.images:
                formatted_image = self._create_formatted_image(image, template)
                image_element = FormattedElement(
                    element_type="image",
                    content=formatted_image
                )
                formatted_slide.content.append(image_element)
            
            return formatted_slide
            
        except Exception as e:
            self.logger.error(f"Error formatting content slide: {e}")
            return None
    
    def _format_references_slide(self, slide: ProcessedSlide, template: TemplateConfig) -> Optional[FormattedSlide]:
        """Format references slide"""
        
        try:
            formatted_slide = FormattedSlide(
                id=slide.id,
                slide_type="referencias",
                template=template,
                source_section=slide.source_section,
                llm_optimized=slide.llm_optimized,
                metadata=slide.metadata
            )
            
            # Title
            formatted_slide.title = FormattedText(
                text=slide.title,
                font=template.fonts["header"],
                color=template.fonts["header"].color,
                alignment=template.layout.header_alignment,
                spacing=template.layout.spacing
            )
            
            # References layout
            ref_layout = template.slide_layouts.get("references_slide")
            ref_font_size = ref_layout.font_size if ref_layout else 16
            ref_line_spacing = ref_layout.line_spacing if ref_layout else 1.2
            
            # Create reference font
            if "body" in template.fonts:
                ref_font = template.fonts["body"]
            else:
                ref_font = template.fonts["title"]
            ref_font.size = ref_font_size
            
            # Process references
            for i, reference in enumerate(slide.content):
                if isinstance(reference, str) and reference.strip():
                    # Format reference text
                    ref_text = self._format_reference_text(reference)
                    
                    ref_element = FormattedElement(
                        element_type="text",
                        content=FormattedText(
                            text=ref_text,
                            font=ref_font,
                            color=template.colors.text,
                            alignment=AlignmentType.LEFT,
                            spacing=int(template.layout.spacing * ref_line_spacing)
                        )
                    )
                    formatted_slide.content.append(ref_element)
            
            return formatted_slide
            
        except Exception as e:
            self.logger.error(f"Error formatting references slide: {e}")
            return None
    
    def _create_formatted_bullet(self, text: str, level: int, template: TemplateConfig) -> FormattedBullet:
        """Create formatted bullet point"""
        
        # Clean up text
        clean_text = text.strip()
        
        # Remove existing bullet markers
        clean_text = re.sub(r'^[-*+]\s*', '', clean_text)
        
        # Detect emphasis (bold/italic)
        font = template.fonts["body"]
        if re.search(r'\*\*(.+?)\*\*', clean_text):
            font = template.fonts.get("emphasis", template.fonts["body"])
            clean_text = re.sub(r'\*\*(.+?)\*\*', r'\1', clean_text)
        
        # Create formatted text
        formatted_text = FormattedText(
            text=clean_text,
            font=font,
            color=font.color,
            alignment=AlignmentType.LEFT,
            spacing=template.layout.spacing
        )
        
        return FormattedBullet(
            text=clean_text,
            level=level,
            style=template.layout.bullet_style,
            formatting=formatted_text
        )
    
    def _create_formatted_image(self, image: ImagePlaceholder, template: TemplateConfig) -> FormattedImage:
        """Create formatted image placeholder"""
        
        # Get image layout settings
        image_layout = template.slide_layouts.get("image_slide")
        max_width = image_layout.image_max_width if image_layout else 600
        max_height = image_layout.image_max_height if image_layout else 400
        
        # Use image dimensions or defaults
        width = min(image.suggested_width, max_width) if image.suggested_width else max_width
        height = min(image.suggested_height, max_height) if image.suggested_height else max_height
        
        # Maintain aspect ratio
        if width and not height:
            height = int(width * 9 / 16)
        elif height and not width:
            width = int(height * 16 / 9)
        
        return FormattedImage(
            description=image.description,
            width=width,
            height=height,
            alignment=template.layout.image_alignment,
            border_color=template.colors.border,
            border_width=2,
            background_color=template.colors.background,
            placeholder_text=f"[{image.description}]"
        )
    
    def _format_reference_text(self, reference: str) -> str:
        """Format reference text for better readability"""
        
        # Clean up reference text
        ref_text = reference.strip()
        
        # Ensure proper spacing after periods
        ref_text = re.sub(r'\.([A-Z])', r'. \1', ref_text)
        
        # Ensure proper spacing around commas
        ref_text = re.sub(r',([^\s])', r', \1', ref_text)
        
        # Make PMID links more readable
        ref_text = re.sub(r'PMID:\s*(\d+)', r'[PMID: \1]', ref_text)
        
        return ref_text
    
    def format_single_slide(
        self, 
        slide: ProcessedSlide, 
        template: TemplateConfig,
        context: Optional[TemplateContext] = None
    ) -> Optional[FormattedSlide]:
        """Format a single slide with template"""
        
        if slide.slide_type == SlideType.TITULO:
            return self._format_title_slide(slide, template, context)
        elif slide.slide_type == SlideType.CONTEUDO:
            return self._format_content_slide(slide, template)
        elif slide.slide_type == SlideType.REFERENCIAS:
            return self._format_references_slide(slide, template)
        else:
            return self._format_content_slide(slide, template)
    
    def update_slide_formatting(
        self, 
        formatted_slide: FormattedSlide, 
        new_template: TemplateConfig
    ) -> FormattedSlide:
        """Update formatting of already formatted slide with new template"""
        
        try:
            # Update template reference
            formatted_slide.template = new_template
            formatted_slide.background = new_template.colors
            formatted_slide.layout = new_template.layout
            
            # Update title formatting
            if formatted_slide.title:
                formatted_slide.title.font = new_template.fonts["header"]
                formatted_slide.title.color = new_template.fonts["header"].color
                formatted_slide.title.alignment = new_template.layout.header_alignment
            
            # Update subtitle formatting  
            if formatted_slide.subtitle:
                formatted_slide.subtitle.font = new_template.fonts["body"]
                formatted_slide.subtitle.color = new_template.fonts["body"].color
            
            # Update content formatting
            for element in formatted_slide.content:
                if element.element_type == "bullet" and isinstance(element.content, FormattedBullet):
                    element.content.formatting.font = new_template.fonts["body"]
                    element.content.formatting.color = new_template.fonts["body"].color
                    element.content.style = new_template.layout.bullet_style
                
                elif element.element_type == "text" and isinstance(element.content, FormattedText):
                    element.content.font = new_template.fonts["body"]
                    element.content.color = new_template.fonts["body"].color
                
                elif element.element_type == "image" and isinstance(element.content, FormattedImage):
                    element.content.alignment = new_template.layout.image_alignment
                    element.content.border_color = new_template.colors.border
                    element.content.background_color = new_template.colors.background
            
            self.logger.debug(f"Updated formatting for slide: {formatted_slide.id}")
            return formatted_slide
            
        except Exception as e:
            self.logger.error(f"Error updating slide formatting: {e}")
            return formatted_slide
    
    def get_slide_formatting_summary(self, formatted_slide: FormattedSlide) -> Dict[str, Any]:
        """Get summary of slide formatting for debugging"""
        
        return {
            "slide_id": formatted_slide.id,
            "slide_type": formatted_slide.slide_type,
            "template_name": formatted_slide.template.name,
            "has_title": formatted_slide.title is not None,
            "has_subtitle": formatted_slide.subtitle is not None,
            "content_elements": len(formatted_slide.content),
            "element_types": [elem.element_type for elem in formatted_slide.content],
            "primary_color": formatted_slide.template.colors.primary,
            "background_color": formatted_slide.template.colors.background,
            "bullet_style": formatted_slide.template.layout.bullet_style.value,
            "llm_optimized": formatted_slide.llm_optimized
        }
    
    def validate_formatted_slide(self, formatted_slide: FormattedSlide) -> List[str]:
        """Validate formatted slide for potential issues"""
        
        issues = []
        
        # Check title
        if not formatted_slide.title or not formatted_slide.title.text.strip():
            issues.append("Slide missing title")
        
        # Check content
        if not formatted_slide.content:
            issues.append("Slide has no content")
        
        # Check for very long content
        for element in formatted_slide.content:
            if element.element_type == "bullet" and isinstance(element.content, FormattedBullet):
                if len(element.content.text) > 150:
                    issues.append(f"Very long bullet point: {len(element.content.text)} characters")
            elif element.element_type == "text" and isinstance(element.content, FormattedText):
                if len(element.content.text) > 200:
                    issues.append(f"Very long text element: {len(element.content.text)} characters")
        
        # Check for too many bullets
        bullet_count = sum(1 for elem in formatted_slide.content if elem.element_type == "bullet")
        if bullet_count > 7:
            issues.append(f"Too many bullet points: {bullet_count} (recommended: 7 or fewer)")
        
        return issues