"""
Basic Markdown Parser for F2 - Parser Markdown Básico
Handles fundamental markdown parsing using marko library
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
import marko
from marko import block, inline

from .models import (
    SectionInfo, ProcessedSlide, SlideType, ImagePlaceholder,
    ValidationResult, ParserInput, ProcessingMetadata
)

logger = logging.getLogger(__name__)

class BasicMarkdownParser:
    """Basic markdown parser using marko library"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".BasicMarkdownParser")
        self.markdown_parser = marko.Markdown()
    
    def parse_markdown(self, content: str) -> ValidationResult:
        """
        Parse markdown content and extract structure
        
        Args:
            content: Raw markdown content
            
        Returns:
            ValidationResult with parsed sections and metadata
        """
        self.logger.debug("Starting basic markdown parsing")
        
        try:
            # Parse with marko
            doc = self.markdown_parser.parse(content)
            
            # Extract sections
            sections = self._extract_sections(content, doc)
            
            # Extract images
            images = self._extract_images(content, doc)
            
            # Extract references
            references = self._extract_references(content)
            
            # Count separators
            separators_count = content.count('---')
            
            # Validate structure
            validation_result = self._validate_parsed_structure(
                sections, images, references, separators_count
            )
            
            # Add parsed data to validation result
            validation_result.parsed_sections = sections
            validation_result.images_found = images
            validation_result.references_found = references
            validation_result.separators_count = separators_count
            
            self.logger.debug(f"Parsing completed: {len(sections)} sections, {len(images)} images")
            return validation_result
            
        except Exception as e:
            self.logger.error(f"Parsing error: {e}", exc_info=True)
            return ValidationResult(
                is_valid=False,
                errors=[f"Erro de parsing: {str(e)}"],
                warnings=[],
                estimated_slides=0,
                sections_found=[],
                has_required_sections=False
            )
    
    def _extract_sections(self, content: str, doc: marko.block.Document) -> List[SectionInfo]:
        """Extract section structure from parsed document"""
        sections = []
        current_section = None
        lines = content.split('\n')
        line_idx = 0
        
        def process_element(element, parent_level=0):
            nonlocal current_section, line_idx
            
            if isinstance(element, block.Heading):
                # Finish current section if exists
                if current_section:
                    current_section.line_end = line_idx - 1
                    sections.append(current_section)
                
                # Start new section
                heading_text = self._extract_text_from_element(element)
                current_section = SectionInfo(
                    title=heading_text,
                    level=element.level,
                    content="",
                    line_start=line_idx,
                    line_end=-1
                )
                
                self.logger.debug(f"Found heading: {heading_text} (level {element.level})")
                
            elif isinstance(element, block.ThematicBreak):
                # Handle --- separators
                if current_section:
                    current_section.separators.append(line_idx)
                
            elif current_section:
                # Add content to current section
                element_text = self._extract_text_from_element(element)
                if element_text.strip():
                    current_section.content += element_text + "\n"
            
            # Process children
            if hasattr(element, 'children'):
                for child in element.children:
                    process_element(child, element.level if isinstance(element, block.Heading) else parent_level)
            
            line_idx += element_text.count('\n') if 'element_text' in locals() else 1
        
        # Process document elements
        for element in doc.children:
            process_element(element)
        
        # Finish last section
        if current_section:
            current_section.line_end = len(lines) - 1
            sections.append(current_section)
        
        return sections
    
    def _extract_text_from_element(self, element) -> str:
        """Extract plain text from marko element"""
        if isinstance(element, str):
            return element
        
        if isinstance(element, inline.RawText):
            return element.children
        
        if isinstance(element, (block.Paragraph, block.Heading)):
            text = ""
            if hasattr(element, 'children'):
                for child in element.children:
                    text += self._extract_text_from_element(child)
            return text
        
        if isinstance(element, block.ListItem):
            text = ""
            if hasattr(element, 'children'):
                for child in element.children:
                    text += "- " + self._extract_text_from_element(child) + "\n"
            return text
        
        if isinstance(element, block.List):
            text = ""
            if hasattr(element, 'children'):
                for child in element.children:
                    text += self._extract_text_from_element(child)
            return text
        
        if hasattr(element, 'children'):
            text = ""
            for child in element.children:
                text += self._extract_text_from_element(child)
            return text
        
        return str(element) if element else ""
    
    def _extract_images(self, content: str, doc: marko.block.Document) -> List[ImagePlaceholder]:
        """Extract image placeholders from content"""
        images = []
        
        # Pattern for markdown images: ![alt text](url "title")
        image_pattern = r'!\[([^\]]*)\](?:\([^)]*\))?'
        
        for match in re.finditer(image_pattern, content):
            alt_text = match.group(1).strip()
            description = alt_text if alt_text else "Imagem sem descrição"
            
            image = ImagePlaceholder(
                description=description,
                alt_text=alt_text
            )
            images.append(image)
            
            self.logger.debug(f"Found image placeholder: {description}")
        
        return images
    
    def _extract_references(self, content: str) -> List[str]:
        """Extract bibliographic references from content"""
        references = []
        lines = content.split('\n')
        
        # Look for numbered references pattern
        reference_patterns = [
            r'^\s*\d+\.\s+(.+)$',  # 1. Author et al.
            r'^\s*\[\d+\]\s+(.+)$',  # [1] Author et al.
            r'^\s*\(\d+\)\s+(.+)$',  # (1) Author et al.
        ]
        
        in_references_section = False
        
        for line in lines:
            line = line.strip()
            
            # Check if we're in references section
            if re.match(r'^#+\s*refer[eê]ncia', line, re.IGNORECASE):
                in_references_section = True
                continue
            
            # Check if we left references section
            if in_references_section and re.match(r'^#+', line):
                in_references_section = False
                continue
            
            # Extract references if in references section
            if in_references_section:
                for pattern in reference_patterns:
                    match = re.match(pattern, line)
                    if match:
                        ref_text = match.group(1).strip()
                        if len(ref_text) > 10:  # Valid reference should be substantial
                            references.append(ref_text)
                            self.logger.debug(f"Found reference: {ref_text[:50]}...")
                            break
        
        return references
    
    def _validate_parsed_structure(
        self, 
        sections: List[SectionInfo], 
        images: List[ImagePlaceholder],
        references: List[str],
        separators_count: int
    ) -> ValidationResult:
        """Validate the parsed structure"""
        
        errors = []
        warnings = []
        
        # Extract section titles for validation
        section_titles = [section.title.lower() for section in sections if section.level <= 2]
        
        # Check required sections
        required_sections = ["introdução", "desenvolvimento", "conclus", "referência"]
        missing_sections = []
        
        for required in required_sections:
            found = any(required in title for title in section_titles)
            if not found:
                missing_sections.append(required.title())
        
        if missing_sections:
            errors.append(f"Seções obrigatórias ausentes: {', '.join(missing_sections)}")
        
        # Estimate total slides
        estimated_slides = 1  # Title slide
        
        for section in sections:
            if section.level <= 2:  # Main sections
                estimated_slides += section.get_estimated_slides()
        
        # Add reference slide if references exist
        if references:
            estimated_slides += 1
        
        # Warnings
        if not images:
            warnings.append("Nenhuma imagem encontrada na apresentação")
        
        if not references:
            warnings.append("Nenhuma referência encontrada")
        
        if estimated_slides > 200:
            warnings.append(f"Apresentação muito longa ({estimated_slides} slides) - será dividida automaticamente")
        
        # Check for empty sections
        empty_sections = [s.title for s in sections if not s.content.strip()]
        if empty_sections:
            warnings.append(f"Seções sem conteúdo: {', '.join(empty_sections)}")
        
        is_valid = len(errors) == 0
        has_required_sections = len(missing_sections) == 0
        
        return ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            estimated_slides=estimated_slides,
            sections_found=section_titles,
            has_required_sections=has_required_sections
        )
    
    def convert_to_slides(self, validation_result: ValidationResult) -> List[ProcessedSlide]:
        """Convert parsed sections to ProcessedSlide objects"""
        slides = []
        
        # Add title slide
        title_slide = ProcessedSlide(
            id="title",
            title="Slide Título",
            content=["Dr. Alain Dutra", "Urologia / Medicina Funcional"],
            slide_type=SlideType.TITULO,
            source_section="title"
        )
        slides.append(title_slide)
        
        # Process each section
        for section in validation_result.parsed_sections:
            section_slides = self._convert_section_to_slides(section)
            slides.extend(section_slides)
        
        # Add references slide if references exist
        if validation_result.references_found:
            ref_slide = ProcessedSlide(
                id="references",
                title="Referências",
                content=validation_result.references_found,
                slide_type=SlideType.REFERENCIAS,
                source_section="referencias"
            )
            slides.append(ref_slide)
        
        self.logger.debug(f"Converted to {len(slides)} slides")
        return slides
    
    def _convert_section_to_slides(self, section: SectionInfo) -> List[ProcessedSlide]:
        """Convert a section to one or more slides"""
        slides = []
        
        if section.level > 3:  # Skip very deep sections
            return slides
        
        # Split content by separators or bullets
        if section.separators:
            # Split by explicit separators
            slides.extend(self._split_by_separators(section))
        else:
            # Create single slide from section
            slide = ProcessedSlide(
                id=f"section_{section.title[:20].replace(' ', '_')}",
                title=section.title,
                content=self._extract_bullets_from_content(section.content),
                slide_type=SlideType.CONTEUDO,
                source_section=section.title
            )
            
            # Add images if any
            section_images = [img for img in section.images]
            slide.images = section_images
            
            slides.append(slide)
        
        return slides
    
    def _split_by_separators(self, section: SectionInfo) -> List[ProcessedSlide]:
        """Split section by --- separators"""
        slides = []
        content_parts = section.content.split('---')
        
        for i, part in enumerate(content_parts):
            if not part.strip():
                continue
            
            slide_title = f"{section.title} ({i+1})" if len(content_parts) > 1 else section.title
            
            slide = ProcessedSlide(
                id=f"section_{section.title[:20].replace(' ', '_')}_{i}",
                title=slide_title,
                content=self._extract_bullets_from_content(part),
                slide_type=SlideType.CONTEUDO,
                source_section=section.title
            )
            slides.append(slide)
        
        return slides
    
    def _extract_bullets_from_content(self, content: str) -> List[str]:
        """Extract bullet points from content"""
        bullets = []
        lines = content.split('\n')
        
        for line in lines:
            line = line.strip()
            if line.startswith(('-', '*', '+')):
                # Remove bullet marker and clean up
                bullet = line[1:].strip()
                if bullet:
                    bullets.append(bullet)
            elif line and not line.startswith('#'):
                # Regular content line - add as bullet if not empty
                if line:
                    bullets.append(line)
        
        return bullets[:7]  # Limit to 7 bullets per slide
    
    def process_content(self, parser_input: ParserInput) -> List[ProcessedSlide]:
        """
        Main processing method - parse content and return slides
        
        Args:
            parser_input: Parser input configuration
            
        Returns:
            List of processed slides
        """
        self.logger.info("Starting basic content processing")
        
        # Parse markdown
        validation_result = self.parse_markdown(parser_input.markdown_content)
        
        if not validation_result.is_valid:
            self.logger.warning(f"Content validation failed: {validation_result.errors}")
            # Still try to process what we can
        
        # Convert to slides
        slides = self.convert_to_slides(validation_result)
        
        self.logger.info(f"Basic processing completed: {len(slides)} slides generated")
        return slides