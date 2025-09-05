"""
Template Orchestrator for F3 - Templates Diferenciados
Main integration point between F2 parser output and F3 template system
"""

import logging
from typing import List, Optional, Dict, Any
from pathlib import Path

# Import F2 models
import sys
sys.path.append(str(Path(__file__).parent.parent))
from parser.models import ParserOutput, ProcessedSlide, SlideType

# Import F3 components
from .models import (
    TemplateConfig, TemplateContext, TemplateApplication, 
    TemplateType, FormattedSlide
)
from .template_manager import TemplateManager
from .slide_formatter import SlideFormatter
from .title_generator import TitleSlideGenerator, TitleSlideOptions

logger = logging.getLogger(__name__)

class TemplateOrchestrator:
    """Main orchestrator for template application workflow"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".TemplateOrchestrator")
        self.template_manager = TemplateManager()
        self.slide_formatter = SlideFormatter()
        self.title_generator = TitleSlideGenerator()
    
    def process_presentation(
        self, 
        parser_output: ParserOutput,
        template_type: str = "medico",  # "medico" or "leigo"
        custom_context: Optional[Dict[str, Any]] = None
    ) -> TemplateApplication:
        """
        Main workflow: F2 Parser Output → F3 Formatted Slides
        
        Args:
            parser_output: Output from F2 parser
            template_type: Type of template to use ("medico" or "leigo")
            custom_context: Optional custom context for template
            
        Returns:
            TemplateApplication with formatted slides ready for F4
        """
        
        self.logger.info(f"Processing presentation with template type: {template_type}")
        
        try:
            # Step 1: Load appropriate template
            template = self._load_template(template_type)
            if not template:
                raise Exception(f"Failed to load template: {template_type}")
            
            # Step 2: Create template context from parser output
            context = self._create_template_context(parser_output, template_type, custom_context)
            
            # Step 3: Generate title slide
            title_slide = self._generate_title_slide(template, context, parser_output.slides)
            
            # Step 4: Apply template to content slides
            content_application = self.slide_formatter.apply_template_to_slides(
                parser_output.slides, template, context
            )
            
            # Step 5: Combine all slides
            all_slides = [title_slide] + content_application.formatted_slides
            
            # Step 6: Create final application result
            final_application = TemplateApplication(
                formatted_slides=all_slides,
                template_used=template,
                processing_notes=self._build_processing_notes(parser_output, template, context),
                warnings=content_application.warnings
            )
            
            self.logger.info(f"Successfully processed presentation: {len(all_slides)} total slides")
            return final_application
            
        except Exception as e:
            self.logger.error(f"Error processing presentation: {e}", exc_info=True)
            # Return empty application with error
            return TemplateApplication(
                formatted_slides=[],
                template_used=self._get_fallback_template(),
                processing_notes=[],
                warnings=[f"Template processing failed: {str(e)}"]
            )
    
    def _load_template(self, template_type: str) -> Optional[TemplateConfig]:
        """Load template configuration"""
        
        try:
            if template_type.lower() == "medico":
                template_id = "medico_profissional"
            elif template_type.lower() == "leigo":
                template_id = "leigo_amigavel"
            else:
                self.logger.warning(f"Unknown template type: {template_type}, defaulting to medico")
                template_id = "medico_profissional"
            
            return self.template_manager.get_template(template_id)
            
        except Exception as e:
            self.logger.error(f"Error loading template: {e}")
            return None
    
    def _create_template_context(
        self, 
        parser_output: ParserOutput,
        template_type: str,
        custom_context: Optional[Dict[str, Any]] = None
    ) -> TemplateContext:
        """Create template context from parser output"""
        
        # Detect presentation title from slides
        presentation_title = self._detect_presentation_title(parser_output.slides)
        
        # Create base context
        context = TemplateContext(
            template_type=TemplateType.MEDICO if template_type.lower() == "medico" else TemplateType.LEIGO,
            presentation_title=presentation_title
        )
        
        # Apply custom context if provided
        if custom_context:
            if "presentation_title" in custom_context:
                context.presentation_title = custom_context["presentation_title"]
            if "presentation_date" in custom_context:
                context.presentation_date = custom_context["presentation_date"]
            if "presentation_event" in custom_context:
                context.presentation_event = custom_context["presentation_event"]
            if "custom_subtitle" in custom_context:
                context.custom_subtitle = custom_context["custom_subtitle"]
        
        self.logger.debug(f"Created template context: {context.presentation_title}")
        return context
    
    def _generate_title_slide(
        self, 
        template: TemplateConfig,
        context: TemplateContext,
        content_slides: List[ProcessedSlide]
    ) -> FormattedSlide:
        """Generate professional title slide"""
        
        # Configure title slide options
        options = TitleSlideOptions(
            include_date=bool(context.presentation_date),
            include_event=bool(context.presentation_event),
            auto_detect_title=not context.presentation_title,
            custom_subtitle=context.custom_subtitle,
            layout_style="centered" if context.template_type == TemplateType.LEIGO else "left_aligned"
        )
        
        return self.title_generator.generate_title_slide(
            template=template,
            context=context,
            options=options,
            content_slides=content_slides
        )
    
    def _detect_presentation_title(self, slides: List[ProcessedSlide]) -> str:
        """Auto-detect presentation title from first slide"""
        
        try:
            # Look for first content slide with meaningful title
            for slide in slides:
                if slide.slide_type == SlideType.CONTEUDO and slide.title:
                    title = slide.title.strip()
                    
                    # Skip common section headers
                    skip_headers = [
                        'introdução', 'introduction', 'desenvolvimento', 'development',
                        'conclusão', 'conclusões', 'conclusion', 'conclusions',
                        'referências', 'references', 'bibliografia', 'bibliography'
                    ]
                    
                    if title.lower() not in skip_headers and len(title) > 10:
                        self.logger.debug(f"Auto-detected title: {title}")
                        return title
            
            return "Apresentação Médica"
            
        except Exception as e:
            self.logger.warning(f"Error detecting title: {e}")
            return "Apresentação Médica"
    
    def _build_processing_notes(
        self, 
        parser_output: ParserOutput,
        template: TemplateConfig,
        context: TemplateContext
    ) -> List[str]:
        """Build processing notes for final report"""
        
        notes = []
        
        # Parser info
        notes.append(f"Processed {len(parser_output.slides)} slides from parser")
        if hasattr(parser_output, 'llm_suggestions') and parser_output.llm_suggestions:
            notes.append(f"Applied {len(parser_output.llm_suggestions)} LLM suggestions")
        if hasattr(parser_output, 'references') and parser_output.references:
            notes.append(f"Formatted {len(parser_output.references)} references")
        
        # Template info
        notes.append(f"Applied template: {template.name}")
        notes.append(f"Target audience: {context.template_type.value}")
        
        # Title info
        if context.presentation_title:
            notes.append(f"Presentation title: {context.presentation_title}")
        
        return notes
    
    def _get_fallback_template(self) -> TemplateConfig:
        """Get basic fallback template"""
        
        try:
            # Try to get a basic template, fallback to medico
            template = self.template_manager.get_template("medico_profissional")
            if template:
                return template
        except Exception:
            pass
        
        try:
            # Last resort - create minimal template
            return TemplateConfig(
                id="fallback",
                name="Fallback Template",
                description="Basic fallback template"
            )
        except Exception:
            # Ultimate fallback
            from .models import TemplateConfig
            return TemplateConfig(
                id="minimal",
                name="Minimal Template", 
                description="Minimal fallback template"
            )
    
    def preview_template_application(
        self, 
        parser_output: ParserOutput,
        template_type: str = "medico"
    ) -> Dict[str, Any]:
        """Preview how template will be applied without full processing"""
        
        try:
            template = self._load_template(template_type)
            if not template:
                return {"error": "Failed to load template"}
            
            context = self._create_template_context(parser_output, template_type)
            
            preview = {
                "template_info": {
                    "name": template.name,
                    "description": template.description,
                    "primary_color": template.colors.primary,
                    "secondary_color": template.colors.secondary,
                    "font_family": template.fonts["title"].family
                },
                "context_info": {
                    "presentation_title": context.presentation_title,
                    "template_type": context.template_type.value,
                    "doctor_name": template.slide_title.doctor_name,
                    "specialty": template.slide_title.specialty
                },
                "slide_preview": {
                    "total_slides": len(parser_output.slides) + 1,  # +1 for title slide
                    "content_slides": len([s for s in parser_output.slides if s.slide_type == SlideType.CONTEUDO]),
                    "reference_slides": len([s for s in parser_output.slides if s.slide_type == SlideType.REFERENCIAS]),
                    "has_images": any(slide.images for slide in parser_output.slides)
                }
            }
            
            return preview
            
        except Exception as e:
            self.logger.error(f"Error creating preview: {e}")
            return {"error": f"Preview failed: {str(e)}"}
    
    def get_available_templates(self) -> List[Dict[str, str]]:
        """Get list of available templates"""
        
        try:
            template_ids = self.template_manager.list_templates()
            templates = [self.template_manager.get_template(tid) for tid in template_ids if self.template_manager.get_template(tid)]
            return [
                {
                    "id": template.id,
                    "name": template.name,
                    "description": template.description,
                    "audience": "Médico" if "medico" in template.id.lower() else "Leigo"
                }
                for template in templates
            ]
        except Exception as e:
            self.logger.error(f"Error getting templates: {e}")
            return []
    
    def validate_parser_output(self, parser_output: ParserOutput) -> List[str]:
        """Validate parser output for template processing"""
        
        issues = []
        
        if not parser_output.slides:
            issues.append("No slides found in parser output")
        
        # Check for content slides
        content_slides = [s for s in parser_output.slides if s.slide_type == SlideType.CONTEUDO]
        if not content_slides:
            issues.append("No content slides found")
        
        # Check slide titles
        slides_without_titles = [s for s in parser_output.slides if not s.title or not s.title.strip()]
        if slides_without_titles:
            issues.append(f"{len(slides_without_titles)} slides missing titles")
        
        # Check for empty content
        empty_slides = [s for s in parser_output.slides if not s.content]
        if empty_slides:
            issues.append(f"{len(empty_slides)} slides have no content")
        
        return issues