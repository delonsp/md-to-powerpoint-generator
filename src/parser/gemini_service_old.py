"""
Google Gemini 2.5 Flash integration for F2 - Parser Markdown Básico
Handles LLM analysis and optimization suggestions
"""

import json
import logging
import time
from typing import List, Dict, Any, Optional, Tuple
import asyncio
from dataclasses import asdict

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    genai = None

from .models import (
    LLMAnalysis, LLMSuggestion, SuggestionType, SectionInfo,
    ProcessedSlide, SlideType
)

logger = logging.getLogger(__name__)

class GeminiService:
    """Service for Google Gemini 2.5 Flash integration"""
    
    def __init__(self, api_key: str, timeout: int = 60, max_retries: int = 3):
        self.api_key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.logger = logging.getLogger(__name__ + ".GeminiService")
        self._model = None
        self._tokens_used = 0
        
        if not GEMINI_AVAILABLE:
            self.logger.warning("Google Generative AI not available - LLM features disabled")
            return
        
        self._initialize_gemini()
    
    def _initialize_gemini(self):
        """Initialize Gemini API connection"""
        if not GEMINI_AVAILABLE or not self.api_key:
            return False
        
        try:
            genai.configure(api_key=self.api_key)
            
            # Use Gemini 2.5 Flash model
            self._model = genai.GenerativeModel(
                model_name="gemini-2.5-flash",
                generation_config={
                    "temperature": 0.1,  # Low creativity, high consistency
                    "top_p": 0.8,
                    "top_k": 40,
                    "max_output_tokens": 8000,
                    "response_mime_type": "application/json"
                }
            )
            
            self.logger.info("Gemini API initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Gemini API: {e}")
            return False
    
    def is_available(self) -> bool:
        """Check if Gemini service is available"""
        return GEMINI_AVAILABLE and self._model is not None
    
    def validate_api_key(self) -> bool:
        """Validate the API key with a simple request"""
        if not self.is_available():
            return False
        
        try:
            response = self._model.generate_content("Test")
            return response is not None
        except Exception as e:
            self.logger.error(f"API key validation failed: {e}")
            return False
    
    def analyze_section(self, section: SectionInfo, template_type: str = "medico") -> LLMAnalysis:
        """
        Analyze a section and provide optimization suggestions
        
        Args:
            section: Section to analyze
            template_type: Target audience type (medico/leigo)
            
        Returns:
            LLMAnalysis with suggestions
        """
        if not self.is_available():
            return LLMAnalysis(
                section_id=section.title,
                original_content=section.content,
                success=False,
                error_message="Gemini API not available"
            )
        
        start_time = time.time()
        
        try:
            # Create analysis prompt
            prompt = self._create_analysis_prompt(section, template_type)
            
            # Make request with retries
            response_data = self._make_request_with_retry(prompt)
            
            if not response_data:
                return LLMAnalysis(
                    section_id=section.title,
                    original_content=section.content,
                    success=False,
                    error_message="No response from Gemini API"
                )
            
            # Parse suggestions
            suggestions = self._parse_suggestions(response_data, section)
            
            processing_time = time.time() - start_time
            
            analysis = LLMAnalysis(
                section_id=section.title,
                original_content=section.content,
                suggestions=suggestions,
                processing_time=processing_time,
                tokens_used=response_data.get("tokens_used", 0),
                success=True
            )
            
            self.logger.debug(f"Section analysis completed: {len(suggestions)} suggestions")
            return analysis
            
        except Exception as e:
            processing_time = time.time() - start_time
            self.logger.error(f"Section analysis failed: {e}", exc_info=True)
            
            return LLMAnalysis(
                section_id=section.title,
                original_content=section.content,
                processing_time=processing_time,
                success=False,
                error_message=str(e)
            )
    
    def _create_analysis_prompt(self, section: SectionInfo, template_type: str) -> str:
        """Create analysis prompt for Gemini"""
        
        audience_context = {
            "medico": "audiência médica profissional com conhecimento técnico avançado",
            "leigo": "público leigo (pacientes) que precisam de linguagem acessível"
        }.get(template_type, "audiência médica")
        
        prompt = f"""
Analise o seguinte conteúdo de apresentação médica em Markdown e sugira otimizações para divisão em slides.

CONTEXTO:
- Audiência: {audience_context}
- Seção atual: {section.title} (nível {section.level})
- Template: {"Profissional" if template_type == "medico" else "Acessível"}

CONTEÚDO:
{section.content}

CRITÉRIOS DE OTIMIZAÇÃO:
1. Cada slide deve ter máximo 7 bullets/pontos
2. Conceitos complexos devem ser divididos logicamente
3. Manter hierarquia científica e fluxo lógico
4. Preservar terminologia médica (para médicos) ou simplificar (para leigos)
5. Considerar densidade de informação por slide

RESPOSTA OBRIGATÓRIA EM JSON:
{{
  "needs_optimization": boolean,
  "suggestions": [
    {{
      "type": "split|reorganize|simplify|merge",
      "confidence": 0.0-1.0,
      "reason": "explicação breve da sugestão",
      "description": "descrição detalhada da otimização",
      "new_structure": [
        {{
          "slide_title": "título do slide",
          "content": ["bullet 1", "bullet 2", "..."]
        }}
      ]
    }}
  ],
  "estimated_slides": number,
  "complexity_score": 0.0-1.0
}}

IMPORTANTE: Responda APENAS com JSON válido, sem texto adicional.
"""
        return prompt.strip()
    
    def _make_request_with_retry(self, prompt: str) -> Optional[Dict[str, Any]]:
        """Make request to Gemini with retry logic"""
        
        for attempt in range(self.max_retries):
            try:
                self.logger.debug(f"Making Gemini request (attempt {attempt + 1})")
                
                response = self._model.generate_content(prompt)
                
                # Check if response is valid and has candidates
                if not response or not response.candidates or len(response.candidates) == 0:
                    self.logger.warning("Empty response from Gemini")
                    continue
                
                # Check if the candidate has parts and text
                candidate = response.candidates[0]
                if not candidate.content or not candidate.content.parts:
                    self.logger.warning("No content in Gemini response")
                    continue
                
                response_text = candidate.content.parts[0].text
                if not response_text:
                    self.logger.warning("Empty text in Gemini response")
                    continue
                
                # Parse JSON response
                response_text = response_text.strip()
                
                # Clean up response (remove markdown code blocks if present)
                if response_text.startswith("```json"):
                    response_text = response_text[7:]
                if response_text.endswith("```"):
                    response_text = response_text[:-3]
                
                response_data = json.loads(response_text)
                
                # Estimate tokens used (rough approximation)
                tokens_estimate = len(prompt.split()) + len(response_text.split())
                response_data["tokens_used"] = tokens_estimate
                self._tokens_used += tokens_estimate
                
                return response_data
                
            except json.JSONDecodeError as e:
                self.logger.warning(f"JSON parsing error (attempt {attempt + 1}): {e}")
                if attempt == self.max_retries - 1:
                    self.logger.error(f"All JSON parsing attempts failed: {response.text if 'response' in locals() else 'No response'}")
                continue
                
            except Exception as e:
                self.logger.warning(f"Request failed (attempt {attempt + 1}): {e}")
                if attempt == self.max_retries - 1:
                    self.logger.error(f"All request attempts failed: {e}")
                    raise
                
                # Wait before retry (exponential backoff)
                wait_time = (2 ** attempt) * 1
                time.sleep(wait_time)
                continue
        
        return None
    
    def _parse_suggestions(self, response_data: Dict[str, Any], section: SectionInfo) -> List[LLMSuggestion]:
        """Parse suggestions from Gemini response"""
        suggestions = []
        
        if not response_data.get("needs_optimization", False):
            return suggestions
        
        raw_suggestions = response_data.get("suggestions", [])
        
        for i, raw_suggestion in enumerate(raw_suggestions):
            try:
                # Map string type to enum
                suggestion_type_str = raw_suggestion.get("type", "split")
                suggestion_type = SuggestionType(suggestion_type_str)
                
                suggestion = LLMSuggestion(
                    section_id=section.title,
                    suggestion_type=suggestion_type,
                    description=raw_suggestion.get("description", ""),
                    original_content=section.content,
                    suggested_structure=raw_suggestion.get("new_structure", []),
                    confidence=float(raw_suggestion.get("confidence", 0.5)),
                    reason=raw_suggestion.get("reason", "")
                )
                
                suggestions.append(suggestion)
                
            except (ValueError, KeyError, TypeError) as e:
                self.logger.warning(f"Invalid suggestion format (suggestion {i}): {e}")
                continue
        
        return suggestions
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get API usage statistics"""
        return {
            "total_tokens_used": self._tokens_used,
            "api_available": self.is_available(),
            "model": "gemini-2.5-flash" if self.is_available() else None
        }
    
    def apply_suggestion(self, suggestion: LLMSuggestion, original_section: SectionInfo) -> List[ProcessedSlide]:
        """
        Apply a suggestion to create optimized slides
        
        Args:
            suggestion: LLM suggestion to apply
            original_section: Original section info
            
        Returns:
            List of optimized processed slides
        """
        slides = []
        
        try:
            for i, slide_structure in enumerate(suggestion.suggested_structure):
                slide_title = slide_structure.get("slide_title", f"{original_section.title} ({i+1})")
                slide_content = slide_structure.get("content", [])
                
                # Ensure content is a list
                if isinstance(slide_content, str):
                    slide_content = [slide_content]
                
                slide = ProcessedSlide(
                    id=f"llm_{original_section.title}_{i}",
                    title=slide_title,
                    content=slide_content[:7],  # Limit to 7 bullets
                    slide_type=SlideType.CONTEUDO,
                    source_section=original_section.title,
                    llm_optimized=True,
                    metadata={
                        "suggestion_type": suggestion.suggestion_type.value,
                        "confidence": suggestion.confidence,
                        "reason": suggestion.reason
                    }
                )
                
                slides.append(slide)
            
            self.logger.debug(f"Applied suggestion: created {len(slides)} optimized slides")
            
        except Exception as e:
            self.logger.error(f"Error applying suggestion: {e}", exc_info=True)
            
            # Fallback: create single slide from original content
            slide = ProcessedSlide(
                id=f"fallback_{original_section.title}",
                title=original_section.title,
                content=original_section.content.split('\n')[:7],
                slide_type=SlideType.CONTEUDO,
                source_section=original_section.title,
                llm_optimized=False
            )
            slides = [slide]
        
        return slides
    
    def batch_analyze_sections(self, sections: List[SectionInfo], template_type: str = "medico") -> Dict[str, LLMAnalysis]:
        """
        Analyze multiple sections in batch with rate limiting
        
        Args:
            sections: List of sections to analyze
            template_type: Target audience type
            
        Returns:
            Dictionary mapping section titles to analysis results
        """
        results = {}
        
        if not self.is_available():
            self.logger.warning("Gemini not available - skipping batch analysis")
            return results
        
        self.logger.info(f"Starting batch analysis of {len(sections)} sections")
        
        for i, section in enumerate(sections):
            self.logger.debug(f"Analyzing section {i+1}/{len(sections)}: {section.title}")
            
            analysis = self.analyze_section(section, template_type)
            results[section.title] = analysis
            
            # Rate limiting: wait between requests
            if i < len(sections) - 1:  # Don't wait after last request
                time.sleep(1)  # 1 second between requests
        
        successful_analyses = sum(1 for analysis in results.values() if analysis.success)
        self.logger.info(f"Batch analysis completed: {successful_analyses}/{len(sections)} successful")
        
        return results