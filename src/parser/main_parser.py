"""
Main Parser for F2 - Parser Markdown Básico
Orchestrates the complete parsing pipeline with LLM analysis and fallback systems
"""

import logging
import time
from typing import List, Dict, Any, Optional, Callable, Tuple
import threading

from .models import (
    ParserInput, ParserOutput, ProcessingMetadata, ProcessedSlide,
    Reference, SectionInfo, ValidationResult, SlideType
)
from .basic_parser import BasicMarkdownParser
from .gemini_service import GeminiService
from .reference_processor import ReferenceProcessor
from .suggestion_manager import SuggestionManager

logger = logging.getLogger(__name__)

class MarkdownParserF2:
    """
    Main parser class that orchestrates the complete F2 parsing pipeline
    """
    
    def __init__(self, parent_window=None):
        self.parent_window = parent_window
        self.logger = logging.getLogger(__name__ + ".MarkdownParserF2")
        
        # Initialize components
        self.basic_parser = BasicMarkdownParser()
        self.gemini_service = None
        self.reference_processor = ReferenceProcessor()
        self.suggestion_manager = SuggestionManager(parent_window)
        
        # Processing state
        self.current_processing = None
        self.abort_requested = False
    
    def initialize_gemini(self, api_key: str, timeout: int = 60, max_retries: int = 3) -> bool:
        """Initialize Gemini service for LLM analysis"""
        try:
            self.gemini_service = GeminiService(api_key, timeout, max_retries)
            
            if self.gemini_service.is_available():
                # Validate API key
                if self.gemini_service.validate_api_key():
                    self.logger.info("Gemini service initialized and validated")
                    return True
                else:
                    self.logger.warning("Gemini API key validation failed")
                    return False
            else:
                self.logger.warning("Gemini service not available")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini service: {e}")
            self.gemini_service = None
            return False
    
    def parse_content(
        self, 
        parser_input: ParserInput,
        progress_callback: Optional[Callable[[float, str], None]] = None
    ) -> ParserOutput:
        """
        Main parsing method - orchestrates the complete pipeline
        
        Args:
            parser_input: Configuration and content to parse
            progress_callback: Optional callback for progress updates (progress: 0-1, message: str)
            
        Returns:
            ParserOutput with processed slides and metadata
        """
        
        self.logger.info("Starting F2 parsing pipeline")
        start_time = time.time()
        self.abort_requested = False
        
        # Initialize progress
        if progress_callback:
            progress_callback(0.05, "Iniciando análise estrutural...")
        
        try:
            # Phase 1: Basic parsing and validation
            validation_result = self._phase1_basic_parsing(parser_input, progress_callback)
            
            if self.abort_requested:
                return self._create_aborted_output("Processamento cancelado pelo usuário")
            
            # Phase 2: LLM analysis (if enabled and available)
            llm_results = {}
            if (parser_input.processing_options.get("enable_llm_analysis", False) and 
                self.gemini_service and self.gemini_service.is_available()):
                llm_results = self._phase2_llm_analysis(validation_result.parsed_sections, parser_input, progress_callback)
            
            if self.abort_requested:
                return self._create_aborted_output("Processamento cancelado pelo usuário")
            
            # Phase 3: Suggestion processing and approval
            optimized_slides = self._phase3_suggestion_processing(llm_results, validation_result.parsed_sections, progress_callback)
            
            if self.abort_requested:
                return self._create_aborted_output("Processamento cancelado pelo usuário")
            
            # Phase 4: Reference processing
            references = self._phase4_reference_processing(parser_input.markdown_content, progress_callback)
            
            if self.abort_requested:
                return self._create_aborted_output("Processamento cancelado pelo usuário")
            
            # Phase 5: Final assembly
            final_slides = self._phase5_final_assembly(validation_result, optimized_slides, references, progress_callback)
            
            # Create metadata
            processing_time = time.time() - start_time
            metadata = self._create_processing_metadata(
                validation_result, llm_results, final_slides, processing_time
            )
            
            if progress_callback:
                progress_callback(1.0, "Processamento concluído!")
            
            self.logger.info(f"F2 parsing completed: {len(final_slides)} slides in {processing_time:.2f}s")
            
            return ParserOutput(
                slides=final_slides,
                references=references,
                metadata=metadata,
                success=True
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"F2 parsing failed: {e}", exc_info=True)
            
            # Try to create fallback output
            try:
                fallback_slides = self.basic_parser.process_content(parser_input)
                metadata = ProcessingMetadata(
                    total_slides=len(fallback_slides),
                    llm_optimizations=0,
                    processing_time=processing_time,
                    fallback_used=True,
                    gemini_tokens_used=0,
                    sections_processed=0,
                    errors_encountered=[str(e)]
                )
                
                return ParserOutput(
                    slides=fallback_slides,
                    references=[],
                    metadata=metadata,
                    success=True  # Fallback succeeded
                )
                
            except Exception as fallback_error:
                self.logger.error(f"Fallback parsing also failed: {fallback_error}")
                return ParserOutput(
                    slides=[],
                    references=[],
                    metadata=ProcessingMetadata(
                        total_slides=0,
                        llm_optimizations=0,
                        processing_time=processing_time,
                        fallback_used=True,
                        gemini_tokens_used=0,
                        sections_processed=0,
                        errors_encountered=[str(e), str(fallback_error)]
                    ),
                    success=False,
                    error_message=str(e)
                )
    
    def _phase1_basic_parsing(
        self, 
        parser_input: ParserInput, 
        progress_callback: Optional[Callable[[float, str], None]]
    ) -> ValidationResult:
        """Phase 1: Basic markdown parsing and structure validation"""
        
        if progress_callback:
            progress_callback(0.1, "Analisando estrutura Markdown...")
        
        self.logger.debug("Phase 1: Basic parsing")
        
        # Parse with basic parser
        validation_result = self.basic_parser.parse_markdown(parser_input.markdown_content)
        
        if not validation_result.is_valid:
            self.logger.warning(f"Structure validation issues: {validation_result.errors}")
            # Continue with warnings - we can still process
        
        if progress_callback:
            progress_callback(0.2, f"Estrutura analisada: {len(validation_result.parsed_sections)} seções")
        
        return validation_result
    
    def _phase2_llm_analysis(
        self, 
        sections: List[SectionInfo], 
        parser_input: ParserInput,
        progress_callback: Optional[Callable[[float, str], None]]
    ) -> Dict[str, Any]:
        """Phase 2: LLM analysis of sections for optimization"""
        
        if progress_callback:
            progress_callback(0.3, "Analisando seções com IA...")
        
        self.logger.debug("Phase 2: LLM analysis")
        
        try:
            # Filter sections that are suitable for LLM analysis
            analyzable_sections = [s for s in sections if s.level <= 2 and len(s.content.strip()) > 50]
            
            if not analyzable_sections:
                self.logger.info("No sections suitable for LLM analysis")
                return {}
            
            # Batch analyze sections
            analysis_results = self.gemini_service.batch_analyze_sections(
                analyzable_sections, 
                parser_input.template_type
            )
            
            if progress_callback:
                successful_analyses = sum(1 for analysis in analysis_results.values() if analysis.success)
                progress_callback(0.5, f"Análise IA: {successful_analyses}/{len(analyzable_sections)} seções processadas")
            
            return analysis_results
            
        except Exception as e:
            self.logger.error(f"LLM analysis failed: {e}")
            if progress_callback:
                progress_callback(0.5, "Análise IA falhou - usando parser básico")
            return {}
    
    def _phase3_suggestion_processing(
        self, 
        llm_results: Dict[str, Any], 
        sections: List[SectionInfo],
        progress_callback: Optional[Callable[[float, str], None]]
    ) -> Dict[str, List[ProcessedSlide]]:
        """Phase 3: Process LLM suggestions and get user approvals"""
        
        if progress_callback:
            progress_callback(0.6, "Processando sugestões...")
        
        self.logger.debug("Phase 3: Suggestion processing")
        
        optimized_slides = {}
        
        try:
            if llm_results:
                # Configure suggestion manager
                auto_approve_simple = parser_input.processing_options.get("auto_approve_simple_suggestions", False)
                self.suggestion_manager.configure(auto_approve_simple=auto_approve_simple)
                
                # Process suggestions with user interaction
                approvals, optimized_slides = self.suggestion_manager.process_analysis_results(
                    llm_results, 
                    sections,
                    progress_callback=lambda msg: progress_callback(0.7, msg) if progress_callback else None
                )
                
                approved_count = sum(1 for approved in approvals.values() if approved)
                if progress_callback:
                    progress_callback(0.8, f"Sugestões processadas: {approved_count} aprovadas")
                
                self.logger.info(f"Suggestion processing: {approved_count}/{len(approvals)} approved")
            
            return optimized_slides
            
        except Exception as e:
            self.logger.error(f"Suggestion processing failed: {e}")
            if progress_callback:
                progress_callback(0.8, "Processamento de sugestões falhou - usando estrutura original")
            return {}
    
    def _phase4_reference_processing(
        self, 
        content: str,
        progress_callback: Optional[Callable[[float, str], None]]
    ) -> List[Reference]:
        """Phase 4: Extract and process references"""
        
        if progress_callback:
            progress_callback(0.85, "Processando referências...")
        
        self.logger.debug("Phase 4: Reference processing")
        
        try:
            references = self.reference_processor.extract_references(content)
            
            # Format to Vancouver and add PMID links
            references = self.reference_processor.generate_pmid_links(references)
            
            if progress_callback:
                progress_callback(0.9, f"Referências processadas: {len(references)} encontradas")
            
            # Validate references
            validation_issues = self.reference_processor.validate_references(references)
            if validation_issues:
                self.logger.warning(f"Reference validation issues: {validation_issues[:3]}")  # Log first 3
            
            return references
            
        except Exception as e:
            self.logger.error(f"Reference processing failed: {e}")
            if progress_callback:
                progress_callback(0.9, "Processamento de referências falhou")
            return []
    
    def _phase5_final_assembly(
        self, 
        validation_result: ValidationResult, 
        optimized_slides: Dict[str, List[ProcessedSlide]],
        references: List[Reference],
        progress_callback: Optional[Callable[[float, str], None]]
    ) -> List[ProcessedSlide]:
        """Phase 5: Assemble final slide collection"""
        
        if progress_callback:
            progress_callback(0.95, "Montando apresentação final...")
        
        self.logger.debug("Phase 5: Final assembly")
        
        final_slides = []
        
        # Add title slide
        title_slide = ProcessedSlide(
            id="title",
            title="Slide Título",
            content=["Dr. Alain Dutra", "Urologia / Medicina Funcional"],
            slide_type=SlideType.TITULO,
            source_section="title"
        )
        final_slides.append(title_slide)
        
        # Process each section
        for section in validation_result.parsed_sections:
            if section.level > 3:  # Skip very deep sections
                continue
                
            # Use optimized slides if available, otherwise create basic slides
            if section.title in optimized_slides:
                section_slides = optimized_slides[section.title]
                final_slides.extend(section_slides)
                self.logger.debug(f"Added {len(section_slides)} optimized slides for {section.title}")
            else:
                # Create basic slides from section
                basic_slides = self.basic_parser._convert_section_to_slides(section)
                final_slides.extend(basic_slides)
                self.logger.debug(f"Added {len(basic_slides)} basic slides for {section.title}")
        
        # Add references slide if references exist
        if references:
            ref_content = self.reference_processor.create_references_slide_content(references)
            ref_slide = ProcessedSlide(
                id="references",
                title="Referências",
                content=ref_content,
                slide_type=SlideType.REFERENCIAS,
                source_section="referencias"
            )
            final_slides.append(ref_slide)
        
        self.logger.debug(f"Final assembly completed: {len(final_slides)} total slides")
        return final_slides
    
    def _create_processing_metadata(
        self, 
        validation_result: ValidationResult,
        llm_results: Dict[str, Any], 
        final_slides: List[ProcessedSlide], 
        processing_time: float
    ) -> ProcessingMetadata:
        """Create processing metadata"""
        
        llm_optimized_count = sum(1 for slide in final_slides if slide.llm_optimized)
        
        # Collect tokens used
        tokens_used = 0
        if self.gemini_service:
            usage_stats = self.gemini_service.get_usage_stats()
            tokens_used = usage_stats.get("total_tokens_used", 0)
        
        return ProcessingMetadata(
            total_slides=len(final_slides),
            llm_optimizations=llm_optimized_count,
            processing_time=processing_time,
            fallback_used=False,
            gemini_tokens_used=tokens_used,
            sections_processed=len(validation_result.parsed_sections),
            errors_encountered=[],
            warnings=validation_result.warnings
        )
    
    def _create_aborted_output(self, message: str) -> ParserOutput:
        """Create output for aborted processing"""
        return ParserOutput(
            slides=[],
            references=[],
            metadata=ProcessingMetadata(
                total_slides=0,
                llm_optimizations=0,
                processing_time=0,
                fallback_used=True,
                gemini_tokens_used=0,
                sections_processed=0,
                errors_encountered=[message]
            ),
            success=False,
            error_message=message
        )
    
    def abort_processing(self):
        """Request abortion of current processing"""
        self.abort_requested = True
        self.logger.info("Processing abortion requested")
    
    def is_gemini_available(self) -> bool:
        """Check if Gemini service is available"""
        return self.gemini_service is not None and self.gemini_service.is_available()
    
    def get_gemini_usage_stats(self) -> Dict[str, Any]:
        """Get Gemini usage statistics"""
        if self.gemini_service:
            return self.gemini_service.get_usage_stats()
        return {"api_available": False}

# Convenience function for F1 integration
def parse_markdown_content(
    content: str,
    template_type: str = "medico",
    enable_llm: bool = False,
    gemini_api_key: str = "",
    progress_callback: Optional[Callable[[float, str], None]] = None,
    parent_window=None
) -> ParserOutput:
    """
    Convenience function for parsing markdown content
    
    Args:
        content: Markdown content to parse
        template_type: Template type (medico/leigo)
        enable_llm: Enable LLM analysis
        gemini_api_key: Gemini API key (if LLM enabled)
        progress_callback: Progress callback function
        parent_window: Parent window for dialogs
        
    Returns:
        ParserOutput with results
    """
    
    # Create parser
    parser = MarkdownParserF2(parent_window)
    
    # Initialize Gemini if requested
    if enable_llm and gemini_api_key:
        parser.initialize_gemini(gemini_api_key)
    
    # Create parser input
    parser_input = ParserInput(
        markdown_content=content,
        template_type=template_type,
        gemini_api_key=gemini_api_key,
        processing_options={
            "enable_llm_analysis": enable_llm,
            "auto_approve_simple_suggestions": False,
            "fallback_on_error": True
        }
    )
    
    # Parse content
    return parser.parse_content(parser_input, progress_callback)