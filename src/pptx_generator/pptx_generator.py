"""
Main PPTX Generator for F4 - Geração PPTX
Converts formatted slides to PowerPoint presentations
"""

import logging
import time
import threading
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any
import subprocess
import os

# python-pptx imports
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE_TYPE

# Import F3 models
import sys
sys.path.append(str(Path(__file__).parent.parent))
from templates.models import FormattedSlide, TemplateApplication

# Import F4 models
from .models import (
    PPTXGenerationConfig, GenerationResult, GeneratedFile, GenerationProgress,
    GenerationError, DivisionPoint, DivisionStrategy, GenerationPhase,
    ProgressCallback
)
from .slide_master import SlideMasterCreator
from .division_manager import DivisionManager
from .file_manager import FileManager

logger = logging.getLogger(__name__)

class PPTXGenerator:
    """Main PowerPoint presentation generator"""
    
    def __init__(self, config: PPTXGenerationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__ + ".PPTXGenerator")
        
        # Initialize managers
        self.master_creator = SlideMasterCreator(config)
        self.division_manager = DivisionManager(config)
        self.file_manager = FileManager(config)
        
        # Progress tracking
        self.progress = GenerationProgress()
        self.progress_callback: Optional[ProgressCallback] = None
        self.start_time = 0.0
        
        # Generation state
        self.current_presentation: Optional[Presentation] = None
        self.slide_master = None
        
        self.logger.info("PPTX Generator initialized")
    
    def generate_presentation(
        self,
        template_application: TemplateApplication,
        progress_callback: Optional[ProgressCallback] = None
    ) -> GenerationResult:
        """
        Main generation pipeline: F3 Templates → PPTX Files
        
        Args:
            template_application: Formatted slides from F3
            progress_callback: Optional callback for progress updates
            
        Returns:
            GenerationResult with files and metadata
        """
        
        self.progress_callback = progress_callback
        self.start_time = time.time()
        
        self.logger.info(f"Starting PPTX generation for {len(template_application.formatted_slides)} slides")
        
        try:
            # Validate configuration
            config_issues = self.config.validate()
            if config_issues:
                raise Exception(f"Configuration issues: {'; '.join(config_issues)}")
            
            # Initialize progress
            self.progress = GenerationProgress(
                total_slides=len(template_application.formatted_slides),
                current_phase=GenerationPhase.INITIALIZING.value
            )
            self._update_progress("Iniciando geração PPTX...")
            
            # Step 1: Determine if division is needed
            needs_division = len(template_application.formatted_slides) > self.config.settings.max_slides_per_file
            
            if needs_division:
                return self._generate_divided_presentation(template_application)
            else:
                return self._generate_single_presentation(template_application)
                
        except Exception as e:
            self.logger.error(f"PPTX generation failed: {e}", exc_info=True)
            return GenerationResult(
                success=False,
                processing_time=time.time() - self.start_time,
                templates_applied=template_application.template_used.name,
                errors=[GenerationError(
                    slide_index=-1,
                    error_type="GenerationFailure",
                    error_message=str(e),
                    recoverable=False
                )]
            )
    
    def _generate_single_presentation(self, template_application: TemplateApplication) -> GenerationResult:
        """Generate a single PPTX file"""
        
        try:
            self.logger.info("Generating single PPTX file")
            
            # Create presentation
            self.progress.current_phase = GenerationPhase.CREATING_MASTER.value
            self._update_progress("Criando slide master personalizado...")
            
            presentation = self._create_presentation_with_master(template_application)
            
            # Process all slides
            self.progress.current_phase = GenerationPhase.PROCESSING_SLIDES.value
            self._update_progress("Processando slides...")
            
            errors = self._process_slides(presentation, template_application.formatted_slides)
            
            # Save presentation
            self.progress.current_phase = GenerationPhase.SAVING_FILES.value
            self._update_progress("Salvando apresentação...")
            
            generated_file = self.file_manager.save_presentation(
                presentation,
                template_application.template_used.name
            )
            
            # Open file if requested
            if self.config.settings.auto_open:
                self.progress.current_phase = GenerationPhase.OPENING_FILES.value
                self._update_progress("Abrindo PowerPoint...")
                self.file_manager.open_file(generated_file.full_path)
            
            # Complete
            self.progress.current_phase = GenerationPhase.COMPLETED.value
            processing_time = time.time() - self.start_time
            
            result = GenerationResult(
                success=True,
                files=[generated_file],
                total_slides=len(template_application.formatted_slides),
                processing_time=processing_time,
                templates_applied=template_application.template_used.name,
                division_applied=False,
                errors=errors
            )
            
            self.logger.info(f"Single PPTX generation completed in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            self.logger.error(f"Single presentation generation failed: {e}", exc_info=True)
            raise
    
    def _generate_divided_presentation(self, template_application: TemplateApplication) -> GenerationResult:
        """Generate multiple PPTX files for large presentations"""
        
        try:
            self.logger.info(f"Generating divided PPTX files for {len(template_application.formatted_slides)} slides")
            
            # Calculate division points
            self.progress.current_phase = GenerationPhase.DIVIDING_FILES.value
            self._update_progress("Calculando divisão inteligente...")
            
            slide_groups = self.division_manager.divide_slides(template_application.formatted_slides)
            self.progress.total_files = len(slide_groups)
            
            generated_files = []
            all_errors = []
            
            # Generate each part
            for i, slide_group in enumerate(slide_groups):
                self.progress.current_file = i + 1
                self.progress.current_phase = GenerationPhase.PROCESSING_SLIDES.value
                self._update_progress(f"Processando parte {i+1} de {len(slide_groups)}...")
                
                try:
                    # Create presentation for this part
                    presentation = self._create_presentation_with_master(template_application)
                    
                    # Process slides for this part
                    errors = self._process_slides(presentation, slide_group, part_number=i+1)
                    all_errors.extend(errors)
                    
                    # Save this part
                    self.progress.current_phase = GenerationPhase.SAVING_FILES.value
                    self._update_progress(f"Salvando parte {i+1}...")
                    
                    generated_file = self.file_manager.save_presentation(
                        presentation,
                        template_application.template_used.name,
                        part_number=i+1
                    )
                    generated_file.slide_count = len(slide_group)
                    generated_files.append(generated_file)
                    
                    self.logger.info(f"Part {i+1} saved: {generated_file.filename} ({len(slide_group)} slides)")
                    
                except Exception as e:
                    self.logger.error(f"Error generating part {i+1}: {e}", exc_info=True)
                    all_errors.append(GenerationError(
                        slide_index=i,
                        error_type="PartGenerationError",
                        error_message=f"Failed to generate part {i+1}: {str(e)}",
                        recoverable=False
                    ))
            
            # Open all files if requested
            if self.config.settings.auto_open and generated_files:
                self.progress.current_phase = GenerationPhase.OPENING_FILES.value
                self._update_progress("Abrindo arquivos...")
                
                for generated_file in generated_files:
                    try:
                        self.file_manager.open_file(generated_file.full_path)
                    except Exception as e:
                        self.logger.warning(f"Failed to open {generated_file.filename}: {e}")
            
            # Complete
            self.progress.current_phase = GenerationPhase.COMPLETED.value
            processing_time = time.time() - self.start_time
            
            result = GenerationResult(
                success=len(generated_files) > 0,
                files=generated_files,
                total_slides=len(template_application.formatted_slides),
                processing_time=processing_time,
                templates_applied=template_application.template_used.name,
                division_applied=True,
                errors=all_errors
            )
            
            self.logger.info(f"Divided PPTX generation completed: {len(generated_files)} files in {processing_time:.2f}s")
            return result
            
        except Exception as e:
            self.logger.error(f"Divided presentation generation failed: {e}", exc_info=True)
            raise
    
    def _create_presentation_with_master(self, template_application: TemplateApplication) -> Presentation:
        """Create a new presentation with custom slide master"""
        
        presentation = Presentation()
        
        # Create and apply slide master
        self.slide_master = self.master_creator.create_slide_master(
            presentation,
            template_application.template_used
        )
        
        return presentation
    
    def _process_slides(
        self, 
        presentation: Presentation, 
        slides: List[FormattedSlide],
        part_number: Optional[int] = None
    ) -> List[GenerationError]:
        """Process slides and add them to the presentation"""
        
        errors = []
        
        for i, formatted_slide in enumerate(slides):
            try:
                self.progress.current_slide = i + 1
                self.progress.section_name = formatted_slide.slide_type
                self._update_progress(
                    f"Processando slide {i+1} de {len(slides)} - {formatted_slide.slide_type}"
                )
                
                # Add slide to presentation
                self._add_slide_to_presentation(presentation, formatted_slide)
                
            except Exception as e:
                self.logger.error(f"Error processing slide {i+1}: {e}", exc_info=True)
                errors.append(GenerationError(
                    slide_index=i,
                    error_type="SlideProcessingError",
                    error_message=str(e),
                    slide_title=formatted_slide.title.text if formatted_slide.title else "Unknown",
                    recoverable=True
                ))
        
        return errors
    
    def _add_slide_to_presentation(self, presentation: Presentation, formatted_slide: FormattedSlide):
        """Add a single formatted slide to the presentation"""
        
        # Choose appropriate layout
        if formatted_slide.slide_type == "titulo":
            slide_layout = presentation.slide_layouts[0]  # Title slide
        else:
            slide_layout = presentation.slide_layouts[1]  # Title and content
        
        # Add slide
        slide = presentation.slides.add_slide(slide_layout)
        
        # Add title
        if formatted_slide.title and slide.shapes.title:
            title_shape = slide.shapes.title
            title_shape.text = formatted_slide.title.text
            
            # Apply title formatting
            self._apply_text_formatting(title_shape, formatted_slide.title)
        
        # Add subtitle (for title slides)
        if formatted_slide.subtitle and hasattr(slide.placeholders, 'subtitle'):
            try:
                subtitle_shape = slide.placeholders[1]  # Subtitle placeholder
                subtitle_shape.text = formatted_slide.subtitle.text
                self._apply_text_formatting(subtitle_shape, formatted_slide.subtitle)
            except:
                # Fallback: add as text box
                self._add_text_as_textbox(slide, formatted_slide.subtitle, top_position=2.0)
        
        # Add content elements
        content_top = 3.0 if formatted_slide.slide_type == "titulo" else 2.5
        
        for j, element in enumerate(formatted_slide.content):
            try:
                content_top = self._add_content_element(slide, element, content_top)
            except Exception as e:
                self.logger.warning(f"Error adding content element {j}: {e}")
                continue
    
    def _add_content_element(self, slide, element, current_top: float) -> float:
        """Add a content element to the slide and return new top position"""
        
        if element.element_type == "text":
            return self._add_text_element(slide, element, current_top)
        elif element.element_type == "bullet":
            return self._add_bullet_element(slide, element, current_top)
        elif element.element_type == "image":
            return self._add_image_element(slide, element, current_top)
        else:
            self.logger.warning(f"Unknown element type: {element.element_type}")
            return current_top
    
    def _add_text_element(self, slide, element, current_top: float) -> float:
        """Add a text element to the slide"""
        
        height = 0.5  # Default height for text
        text_box = slide.shapes.add_textbox(
            Inches(self.config.dimensions.margin_left),
            Inches(current_top),
            Inches(self.config.dimensions.width - self.config.dimensions.margin_left - self.config.dimensions.margin_right),
            Inches(height)
        )
        
        text_frame = text_box.text_frame
        text_frame.text = element.content.text
        
        # Apply formatting
        self._apply_text_formatting(text_box, element.content)
        
        return current_top + height + 0.2
    
    def _add_bullet_element(self, slide, element, current_top: float) -> float:
        """Add a bullet point element to the slide"""
        
        height = 0.4  # Height for bullet points
        left_margin = self.config.dimensions.margin_left + (element.content.level * 0.3)
        
        text_box = slide.shapes.add_textbox(
            Inches(left_margin),
            Inches(current_top),
            Inches(self.config.dimensions.width - left_margin - self.config.dimensions.margin_right),
            Inches(height)
        )
        
        text_frame = text_box.text_frame
        text_frame.text = f"• {element.content.text}"
        
        # Apply formatting
        self._apply_text_formatting(text_box, element.content.formatting)
        
        return current_top + height + 0.1
    
    def _add_image_element(self, slide, element, current_top: float) -> float:
        """Add an image placeholder to the slide"""
        
        config = self.config.placeholder_config
        
        # Calculate position (centered horizontally)
        left = (self.config.dimensions.width - config.width) / 2
        
        # Add placeholder shape
        placeholder = slide.shapes.add_textbox(
            Inches(left),
            Inches(current_top),
            Inches(config.width),
            Inches(config.height)
        )
        
        # Configure placeholder
        text_frame = placeholder.text_frame
        text_frame.text = element.content.placeholder_text
        
        # Style the placeholder
        for paragraph in text_frame.paragraphs:
            paragraph.alignment = PP_ALIGN.CENTER
            for run in paragraph.runs:
                run.font.size = Pt(config.font_size)
                run.font.color.rgb = RGBColor.from_string(config.text_color.lstrip('#'))
        
        # Add border
        line = placeholder.line
        line.color.rgb = RGBColor.from_string(config.border_color.lstrip('#'))
        line.width = Pt(config.border_width)
        
        # Background
        fill = placeholder.fill
        fill.solid()
        fill.fore_color.rgb = RGBColor.from_string(config.background_color.lstrip('#'))
        
        return current_top + config.height + 0.3
    
    def _add_text_as_textbox(self, slide, formatted_text, top_position: float):
        """Add formatted text as a text box"""
        
        text_box = slide.shapes.add_textbox(
            Inches(self.config.dimensions.margin_left),
            Inches(top_position),
            Inches(self.config.dimensions.width - self.config.dimensions.margin_left - self.config.dimensions.margin_right),
            Inches(0.5)
        )
        
        text_frame = text_box.text_frame
        text_frame.text = formatted_text.text
        
        self._apply_text_formatting(text_box, formatted_text)
    
    def _apply_text_formatting(self, text_shape, formatted_text):
        """Apply formatting to a text shape"""
        
        try:
            text_frame = text_shape.text_frame
            
            for paragraph in text_frame.paragraphs:
                # Alignment
                if hasattr(formatted_text, 'alignment'):
                    if formatted_text.alignment.value == "center":
                        paragraph.alignment = PP_ALIGN.CENTER
                    elif formatted_text.alignment.value == "right":
                        paragraph.alignment = PP_ALIGN.RIGHT
                    else:
                        paragraph.alignment = PP_ALIGN.LEFT
                
                # Font formatting
                for run in paragraph.runs:
                    font = run.font
                    
                    if hasattr(formatted_text, 'font'):
                        font.name = formatted_text.font.family
                        font.size = Pt(formatted_text.font.size)
                        font.bold = formatted_text.font.bold
                        font.italic = formatted_text.font.italic
                        font.color.rgb = RGBColor.from_string(formatted_text.font.color.lstrip('#'))
                    
        except Exception as e:
            self.logger.warning(f"Error applying text formatting: {e}")
    
    def _update_progress(self, message: str):
        """Update progress and call callback if provided"""
        
        if self.progress_callback:
            # Estimate remaining time
            if self.progress.current_slide > 0:
                elapsed = time.time() - self.start_time
                rate = elapsed / self.progress.current_slide
                remaining_slides = self.progress.total_slides - self.progress.current_slide
                self.progress.estimated_time_remaining = remaining_slides * rate
            
            self.progress_callback(self.progress)
        
        self.logger.debug(f"Progress: {message}")
    
    def cleanup(self):
        """Cleanup resources"""
        self.current_presentation = None
        self.slide_master = None
        self.logger.debug("PPTX Generator cleanup completed")