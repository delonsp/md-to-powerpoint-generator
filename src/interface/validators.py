"""
Markdown validation module for MD to PowerPoint Generator
Handles validation of markdown structure and content
"""

import re
import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class ValidationResult:
    """Result of markdown validation"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    estimated_slides: int
    sections_found: List[str]
    has_required_sections: bool

class MarkdownValidator:
    """Validates markdown content for presentation generation"""
    
    # Required sections for medical presentations
    REQUIRED_SECTIONS = [
        "introdução",
        "desenvolvimento", 
        "conclus",  # Partial match for "conclusão", "conclusões"
        "referência"  # Partial match for "referência", "referências"
    ]
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".MarkdownValidator")
    
    def validate_markdown(self, content: str) -> ValidationResult:
        """
        Validate markdown content for presentation generation
        
        Args:
            content: Raw markdown content
            
        Returns:
            ValidationResult with validation status and details
        """
        self.logger.debug("Starting markdown validation")
        
        if not content or not content.strip():
            return ValidationResult(
                is_valid=False,
                errors=["Conteúdo vazio ou inválido"],
                warnings=[],
                estimated_slides=0,
                sections_found=[],
                has_required_sections=False
            )
        
        errors = []
        warnings = []
        sections_found = []
        
        # Extract headers and analyze structure
        headers = self._extract_headers(content)
        sections_found = [h['text'].lower() for h in headers if h['level'] == 2]
        
        # Check required sections
        has_required = self._check_required_sections(sections_found)
        if not has_required['all_found']:
            missing = has_required['missing']
            errors.append(f"Seções obrigatórias ausentes: {', '.join(missing)}")
        
        # Estimate slide count
        estimated_slides = self._estimate_slide_count(content, headers)
        
        # Check for common issues
        content_warnings = self._check_content_issues(content)
        warnings.extend(content_warnings)
        
        # Validate structure
        structure_errors = self._validate_structure(content, headers)
        errors.extend(structure_errors)
        
        is_valid = len(errors) == 0
        
        result = ValidationResult(
            is_valid=is_valid,
            errors=errors,
            warnings=warnings,
            estimated_slides=estimated_slides,
            sections_found=sections_found,
            has_required_sections=has_required['all_found']
        )
        
        self.logger.debug(f"Validation complete: valid={is_valid}, slides={estimated_slides}")
        return result
    
    def _extract_headers(self, content: str) -> List[Dict]:
        """Extract all headers from markdown content"""
        headers = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            line = line.strip()
            if line.startswith('#'):
                # Count # characters to determine level
                level = 0
                for char in line:
                    if char == '#':
                        level += 1
                    else:
                        break
                
                # Extract header text
                header_text = line[level:].strip()
                if header_text:
                    headers.append({
                        'level': level,
                        'text': header_text,
                        'line': i + 1
                    })
        
        return headers
    
    def _check_required_sections(self, sections_found: List[str]) -> Dict:
        """Check if all required sections are present"""
        found_required = []
        missing_required = []
        
        for required in self.REQUIRED_SECTIONS:
            found = False
            for section in sections_found:
                if required in section.lower():
                    found = True
                    found_required.append(required)
                    break
            
            if not found:
                missing_required.append(required.title())
        
        return {
            'all_found': len(missing_required) == 0,
            'found': found_required,
            'missing': missing_required
        }
    
    def _estimate_slide_count(self, content: str, headers: List[Dict]) -> int:
        """Estimate number of slides that will be generated"""
        slide_count = 1  # Title slide
        
        # Count level 2 and 3 headers as potential slides
        for header in headers:
            if header['level'] in [2, 3]:
                slide_count += 1
        
        # Count explicit separators
        separators = content.count('---')
        slide_count += separators
        
        # Count bullet points and estimate slides from density
        bullet_lines = len(re.findall(r'^\s*[-*+]\s', content, re.MULTILINE))
        
        # Rough heuristic: 7 bullets per slide maximum
        if bullet_lines > 0:
            estimated_from_bullets = max(1, bullet_lines // 7)
            slide_count = max(slide_count, estimated_from_bullets)
        
        # Count image placeholders
        image_placeholders = len(re.findall(r'!\[.*?\]', content))
        
        # Images might add slides if there are many
        if image_placeholders > 10:
            slide_count += image_placeholders // 3
        
        return slide_count
    
    def _check_content_issues(self, content: str) -> List[str]:
        """Check for potential content issues and return warnings"""
        warnings = []
        
        # Check for very long content
        if len(content) > 100000:
            warnings.append("Conteúdo muito longo (>100k chars) - processamento pode ser lento")
        
        # Check for missing image descriptions
        empty_images = re.findall(r'!\[\s*\]', content)
        if empty_images:
            warnings.append(f"Encontradas {len(empty_images)} imagens sem descrição")
        
        # Check for potential encoding issues
        if any(ord(char) > 127 for char in content):
            # Check for common problematic characters
            problematic = re.findall(r'[^\x00-\x7F]+', content)
            if len(problematic) > 50:  # Threshold for concern
                warnings.append("Muitos caracteres especiais - verificar encoding")
        
        # Check slide density
        lines = content.split('\n')
        non_empty_lines = [line for line in lines if line.strip()]
        if len(non_empty_lines) < 20:
            warnings.append("Conteúdo muito curto - apresentação pode ter poucos slides")
        
        return warnings
    
    def _validate_structure(self, content: str, headers: List[Dict]) -> List[str]:
        """Validate markdown structure for common issues"""
        errors = []
        
        # Check for headers without content
        lines = content.split('\n')
        for i, header in enumerate(headers):
            line_idx = header['line'] - 1
            
            # Check if header is followed by content or another header soon
            has_content = False
            for j in range(line_idx + 1, min(line_idx + 5, len(lines))):
                if j < len(lines) and lines[j].strip():
                    if not lines[j].strip().startswith('#'):
                        has_content = True
                        break
            
            if not has_content:
                errors.append(f"Header '{header['text']}' sem conteúdo na linha {header['line']}")
        
        # Check for inconsistent bullet formatting
        bullet_patterns = [
            len(re.findall(r'^\s*-\s', content, re.MULTILINE)),
            len(re.findall(r'^\s*\*\s', content, re.MULTILINE)),
            len(re.findall(r'^\s*\+\s', content, re.MULTILINE))
        ]
        
        used_patterns = sum(1 for count in bullet_patterns if count > 0)
        if used_patterns > 1:
            errors.append("Múltiplos tipos de bullets detectados - usar formato consistente")
        
        return errors

# Convenience function for quick validation
def validate_markdown_content(content: str) -> ValidationResult:
    """Quick validation function"""
    validator = MarkdownValidator()
    return validator.validate_markdown(content)