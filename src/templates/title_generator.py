"""
Title Slide Generator for F3 - Templates Diferenciados
Handles automatic generation of professional title slides
"""

import logging
import re
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass

# Import F2 models
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from parser.models import ProcessedSlide, SlideType

from .models import (
    TemplateConfig, FormattedSlide, FormattedText, FormattedElement,
    TemplateContext, AlignmentType, SlideTitleConfig
)

logger = logging.getLogger(__name__)

@dataclass
class TitleSlideOptions:
    """Options for title slide generation"""
    include_date: bool = True
    include_event: bool = True
    auto_detect_title: bool = True
    custom_subtitle: str = ""
    layout_style: str = "centered"  # centered, left_aligned, minimal
    
class TitleSlideGenerator:
    """Generates professional title slides with template styling"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".TitleSlideGenerator")
    
    def generate_title_slide(
        self,
        template: TemplateConfig,
        context: Optional[TemplateContext] = None,
        options: Optional[TitleSlideOptions] = None,
        content_slides: Optional[List[ProcessedSlide]] = None
    ) -> FormattedSlide:
        """
        Generate a formatted title slide
        
        Args:
            template: Template configuration to use
            context: Template context with presentation info
            options: Title slide generation options
            content_slides: Content slides for title auto-detection
            
        Returns:
            FormattedSlide ready for presentation
        """
        
        self.logger.debug("Generating title slide")
        
        if options is None:
            options = TitleSlideOptions()
        
        # Auto-detect presentation title if requested
        presentation_title = ""
        if context and context.presentation_title:
            presentation_title = context.presentation_title
        elif options.auto_detect_title and content_slides:
            presentation_title = self._auto_detect_title(content_slides)
        
        # Create base slide
        title_slide = FormattedSlide(
            id="title_slide",
            slide_type="titulo",
            template=template,
            source_section="title"
        )
        
        # Get layout configuration
        title_layout = template.slide_layouts.get("title_slide")
        
        # Generate slide content based on layout style
        if options.layout_style == "minimal":
            self._generate_minimal_layout(title_slide, template, presentation_title, options, context)
        elif options.layout_style == "left_aligned":
            self._generate_left_aligned_layout(title_slide, template, presentation_title, options, context)
        else:  # centered (default)
            self._generate_centered_layout(title_slide, template, presentation_title, options, context)
        
        self.logger.debug(f"Generated title slide with {len(title_slide.content)} elements")
        return title_slide
    
    def _generate_centered_layout(
        self,
        slide: FormattedSlide,
        template: TemplateConfig,
        presentation_title: str,
        options: TitleSlideOptions,
        context: Optional[TemplateContext]
    ):
        """Generate centered layout title slide"""
        
        # Main title - Doctor name
        slide.title = FormattedText(
            text=template.slide_title.doctor_name,
            font=template.fonts["title"],
            color=template.fonts["title"].color,
            alignment=AlignmentType.CENTER,
            spacing=template.layout.spacing * 2
        )
        
        # Subtitle - Specialty
        specialty_text = template.slide_title.specialty
        if template.slide_title.subtitle:
            specialty_text += f" | {template.slide_title.subtitle}"
        
        slide.subtitle = FormattedText(
            text=specialty_text,
            font=template.fonts["header"],
            color=template.fonts["header"].color,
            alignment=AlignmentType.CENTER,
            spacing=template.layout.spacing * 2
        )
        
        # Presentation title (if available)
        if presentation_title:
            title_element = FormattedElement(
                element_type="text",
                content=FormattedText(
                    text=presentation_title,
                    font=template.fonts["body"],
                    color=template.colors.primary,
                    alignment=AlignmentType.CENTER,
                    spacing=template.layout.spacing * 3
                )
            )
            slide.content.append(title_element)
        
        # Date and event info
        if options.include_date or options.include_event:
            info_text = self._build_info_text(context, options)
            if info_text:
                info_element = FormattedElement(
                    element_type="text",
                    content=FormattedText(
                        text=info_text,
                        font=template.fonts["caption"],
                        color=template.fonts["caption"].color,
                        alignment=AlignmentType.CENTER,
                        spacing=template.layout.spacing
                    )
                )
                slide.content.append(info_element)
        
        # Custom subtitle if provided
        if options.custom_subtitle:
            custom_element = FormattedElement(
                element_type="text",
                content=FormattedText(
                    text=options.custom_subtitle,
                    font=template.fonts["body"],
                    color=template.fonts["body"].color,
                    alignment=AlignmentType.CENTER,
                    spacing=template.layout.spacing * 2
                )
            )
            slide.content.append(custom_element)
    
    def _generate_left_aligned_layout(
        self,
        slide: FormattedSlide,
        template: TemplateConfig,
        presentation_title: str,
        options: TitleSlideOptions,
        context: Optional[TemplateContext]
    ):
        """Generate left-aligned layout title slide"""
        
        # Main title - Doctor name (left aligned)
        slide.title = FormattedText(
            text=template.slide_title.doctor_name,
            font=template.fonts["title"],
            color=template.fonts["title"].color,
            alignment=AlignmentType.LEFT,
            spacing=template.layout.spacing
        )
        
        # Subtitle - Specialty (left aligned)
        slide.subtitle = FormattedText(
            text=template.slide_title.specialty,
            font=template.fonts["header"],
            color=template.fonts["header"].color,
            alignment=AlignmentType.LEFT,
            spacing=template.layout.spacing * 2
        )
        
        # Presentation title
        if presentation_title:
            title_element = FormattedElement(
                element_type="text",
                content=FormattedText(
                    text=presentation_title,
                    font=template.fonts["body"],
                    color=template.colors.primary,
                    alignment=AlignmentType.LEFT,
                    spacing=template.layout.spacing * 2
                )
            )
            slide.content.append(title_element)
        
        # Additional subtitle
        if template.slide_title.subtitle:
            subtitle_element = FormattedElement(
                element_type="text",
                content=FormattedText(
                    text=template.slide_title.subtitle,
                    font=template.fonts["body"],
                    color=template.fonts["body"].color,
                    alignment=AlignmentType.LEFT,
                    spacing=template.layout.spacing
                )
            )
            slide.content.append(subtitle_element)
        
        # Date/event info at bottom
        if options.include_date or options.include_event:
            info_text = self._build_info_text(context, options)
            if info_text:
                info_element = FormattedElement(
                    element_type="text",
                    content=FormattedText(
                        text=info_text,
                        font=template.fonts["caption"],
                        color=template.fonts["caption"].color,
                        alignment=AlignmentType.LEFT,
                        spacing=template.layout.spacing
                    )
                )
                slide.content.append(info_element)
    
    def _generate_minimal_layout(
        self,
        slide: FormattedSlide,
        template: TemplateConfig,
        presentation_title: str,
        options: TitleSlideOptions,
        context: Optional[TemplateContext]
    ):
        """Generate minimal layout title slide"""
        
        # Just doctor name as main title
        slide.title = FormattedText(
            text=template.slide_title.doctor_name,
            font=template.fonts["title"],
            color=template.fonts["title"].color,
            alignment=AlignmentType.CENTER,
            spacing=template.layout.spacing
        )
        
        # Presentation title as subtitle if available
        if presentation_title:
            slide.subtitle = FormattedText(
                text=presentation_title,
                font=template.fonts["header"],
                color=template.fonts["header"].color,
                alignment=AlignmentType.CENTER,
                spacing=template.layout.spacing * 2
            )
        else:
            # Use specialty as subtitle
            slide.subtitle = FormattedText(
                text=template.slide_title.specialty,
                font=template.fonts["body"],
                color=template.fonts["body"].color,
                alignment=AlignmentType.CENTER,
                spacing=template.layout.spacing
            )
    
    def _auto_detect_title(self, slides: List[ProcessedSlide]) -> str:
        """Auto-detect presentation title from content slides"""
        
        try:
            # Look for first level 1 heading
            for slide in slides:
                if slide.slide_type == SlideType.CONTEUDO:
                    title = slide.title.strip()
                    
                    # Skip common section headers
                    skip_headers = [
                        'introdução', 'introduction', 'desenvolvimento', 'development',
                        'conclusão', 'conclusões', 'conclusion', 'conclusions',
                        'referências', 'references', 'bibliografia', 'bibliography'
                    ]
                    
                    if title.lower() not in skip_headers and len(title) > 10:
                        # Clean up title
                        clean_title = self._clean_title_text(title)
                        if clean_title:
                            self.logger.debug(f"Auto-detected title: {clean_title}")
                            return clean_title
            
            # Fallback - look for any meaningful title
            for slide in slides:
                if slide.slide_type == SlideType.CONTEUDO and len(slide.title) > 5:
                    clean_title = self._clean_title_text(slide.title)
                    if clean_title and not any(skip in clean_title.lower() for skip in skip_headers):
                        return clean_title
            
            return "Apresentação Médica"
            
        except Exception as e:
            self.logger.warning(f"Error auto-detecting title: {e}")
            return "Apresentação Médica"
    
    def _clean_title_text(self, title: str) -> str:
        """Clean and format title text"""
        
        # Remove markdown headers
        title = re.sub(r'^#+\s*', '', title)
        
        # Remove extra whitespace
        title = re.sub(r'\s+', ' ', title).strip()
        
        # Capitalize properly
        if title:
            # Simple title case - capitalize first letter and after certain punctuation
            title = title[0].upper() + title[1:] if len(title) > 1 else title.upper()
            
            # Capitalize after colons and hyphens
            title = re.sub(r'([:\-])\s*([a-z])', lambda m: m.group(1) + ' ' + m.group(2).upper(), title)
        
        return title
    
    def _build_info_text(self, context: Optional[TemplateContext], options: TitleSlideOptions) -> str:
        """Build info text with date and event information"""
        
        info_parts = []
        
        # Add date
        if options.include_date:
            date_text = ""
            if context and context.presentation_date:
                date_text = context.presentation_date
            else:
                # Use current date
                date_text = datetime.now().strftime("%d/%m/%Y")
            
            if date_text:
                info_parts.append(date_text)
        
        # Add event
        if options.include_event and context and context.presentation_event:
            info_parts.append(context.presentation_event)
        
        return " | ".join(info_parts)
    
    def create_custom_title_slide(
        self,
        template: TemplateConfig,
        custom_title: str,
        custom_subtitle: str = "",
        layout_style: str = "centered"
    ) -> FormattedSlide:
        """Create a custom title slide with specific content"""
        
        options = TitleSlideOptions(
            auto_detect_title=False,
            custom_subtitle=custom_subtitle,
            layout_style=layout_style,
            include_date=False,
            include_event=False
        )
        
        context = TemplateContext(
            template_type=template.id,
            presentation_title=custom_title
        )
        
        return self.generate_title_slide(template, context, options)
    
    def update_title_slide_content(
        self,
        existing_slide: FormattedSlide,
        new_title: str = "",
        new_subtitle: str = "",
        new_info: str = ""
    ) -> FormattedSlide:
        """Update existing title slide with new content"""
        
        try:
            # Update title
            if new_title and existing_slide.title:
                existing_slide.title.text = new_title
            
            # Update subtitle
            if new_subtitle and existing_slide.subtitle:
                existing_slide.subtitle.text = new_subtitle
            
            # Update or add info element
            if new_info:
                # Look for existing info element
                info_element_found = False
                for element in existing_slide.content:
                    if (element.element_type == "text" and 
                        hasattr(element.content, 'font') and
                        element.content.font == existing_slide.template.fonts.get("caption")):
                        element.content.text = new_info
                        info_element_found = True
                        break
                
                # Add new info element if not found
                if not info_element_found:
                    info_element = FormattedElement(
                        element_type="text",
                        content=FormattedText(
                            text=new_info,
                            font=existing_slide.template.fonts["caption"],
                            color=existing_slide.template.fonts["caption"].color,
                            alignment=AlignmentType.CENTER,
                            spacing=existing_slide.template.layout.spacing
                        )
                    )
                    existing_slide.content.append(info_element)
            
            self.logger.debug("Updated title slide content")
            return existing_slide
            
        except Exception as e:
            self.logger.error(f"Error updating title slide: {e}")
            return existing_slide
    
    def validate_title_slide(self, slide: FormattedSlide) -> List[str]:
        """Validate title slide for completeness and quality"""
        
        issues = []
        
        # Check required elements
        if not slide.title or not slide.title.text.strip():
            issues.append("Title slide missing main title")
        
        if not slide.subtitle or not slide.subtitle.text.strip():
            issues.append("Title slide missing subtitle")
        
        # Check title length
        if slide.title and len(slide.title.text) > 60:
            issues.append(f"Title very long: {len(slide.title.text)} characters")
        
        # Check subtitle length  
        if slide.subtitle and len(slide.subtitle.text) > 100:
            issues.append(f"Subtitle very long: {len(slide.subtitle.text)} characters")
        
        # Check for too much content
        if len(slide.content) > 5:
            issues.append(f"Too many content elements on title slide: {len(slide.content)}")
        
        return issues
    
    def get_title_slide_variants(
        self,
        template: TemplateConfig,
        base_title: str,
        context: Optional[TemplateContext] = None
    ) -> Dict[str, FormattedSlide]:
        """Generate multiple title slide layout variants"""
        
        variants = {}
        
        # Centered layout
        centered_context = TemplateContext(
            template_type=template.id,
            presentation_title=base_title
        ) if not context else context
        
        variants["centered"] = self.generate_title_slide(
            template, 
            centered_context,
            TitleSlideOptions(layout_style="centered")
        )
        
        # Left aligned layout
        variants["left_aligned"] = self.generate_title_slide(
            template,
            centered_context, 
            TitleSlideOptions(layout_style="left_aligned")
        )
        
        # Minimal layout
        variants["minimal"] = self.generate_title_slide(
            template,
            centered_context,
            TitleSlideOptions(layout_style="minimal")
        )
        
        return variants