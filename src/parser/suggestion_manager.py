"""
LLM Suggestion Management System for F2 - Parser Markdown Básico
Handles approval, application and management of LLM optimization suggestions
"""

import logging
import tkinter as tk
from tkinter import messagebox
from typing import List, Dict, Any, Optional, Callable, Tuple
import customtkinter as ctk
import threading
from dataclasses import asdict

from .models import (
    LLMAnalysis, LLMSuggestion, SuggestionType, SectionInfo,
    ProcessedSlide, SlideType
)
from .gemini_service import GeminiService

logger = logging.getLogger(__name__)

class SuggestionApprovalDialog(ctk.CTkToplevel):
    """Modal dialog for approving LLM suggestions"""
    
    def __init__(self, parent, suggestion: LLMSuggestion, section: SectionInfo):
        super().__init__(parent)
        
        self.suggestion = suggestion
        self.section = section
        self.result = None  # Will be set to True/False
        
        self.title("Sugestão de Otimização")
        self.geometry("800x600")
        self.resizable(True, True)
        
        # Make modal
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        self._center_window()
        
        # Wait for result
        self.protocol("WM_DELETE_WINDOW", self._on_cancel)
    
    def _create_widgets(self):
        """Create dialog widgets"""
        
        # Main frame
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        title_label = ctk.CTkLabel(
            main_frame,
            text="Sugestão de Otimização",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Description
        desc_text = f"A IA sugere {self._get_action_description()} a seção '{self.section.title}'"
        desc_label = ctk.CTkLabel(
            main_frame,
            text=desc_text,
            font=ctk.CTkFont(size=14),
            wraplength=700
        )
        desc_label.pack(pady=(0, 10))
        
        # Confidence and reason
        info_frame = ctk.CTkFrame(main_frame)
        info_frame.pack(fill="x", pady=(0, 20))
        
        confidence_label = ctk.CTkLabel(
            info_frame,
            text=f"Confiança: {self.suggestion.confidence:.1%}",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        confidence_label.pack(side="left", padx=10, pady=10)
        
        if self.suggestion.reason:
            reason_label = ctk.CTkLabel(
                info_frame,
                text=f"Motivo: {self.suggestion.reason}",
                font=ctk.CTkFont(size=12),
                wraplength=500
            )
            reason_label.pack(side="right", padx=10, pady=10)
        
        # Comparison frame
        comparison_frame = ctk.CTkFrame(main_frame)
        comparison_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # Original content
        original_frame = ctk.CTkFrame(comparison_frame)
        original_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        original_title = ctk.CTkLabel(
            original_frame,
            text="ORIGINAL",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        original_title.pack(pady=10)
        
        original_text = ctk.CTkTextbox(original_frame, height=300)
        original_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        original_text.insert("1.0", self._format_original_content())
        original_text.configure(state="disabled")
        
        # Suggested content
        suggested_frame = ctk.CTkFrame(comparison_frame)
        suggested_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        suggested_title = ctk.CTkLabel(
            suggested_frame,
            text="SUGERIDO",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        suggested_title.pack(pady=10)
        
        suggested_text = ctk.CTkTextbox(suggested_frame, height=300)
        suggested_text.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        suggested_text.insert("1.0", self._format_suggested_content())
        suggested_text.configure(state="disabled")
        
        # Buttons
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.pack(fill="x", pady=(10, 0))
        
        accept_button = ctk.CTkButton(
            button_frame,
            text="Aceitar",
            command=self._on_accept,
            font=ctk.CTkFont(size=14, weight="bold"),
            width=120,
            height=40
        )
        accept_button.pack(side="right", padx=(10, 0))
        
        reject_button = ctk.CTkButton(
            button_frame,
            text="Manter Original",
            command=self._on_reject,
            font=ctk.CTkFont(size=14),
            width=140,
            height=40
        )
        reject_button.pack(side="right")
    
    def _get_action_description(self) -> str:
        """Get human-readable description of suggestion action"""
        actions = {
            SuggestionType.SPLIT: "dividir",
            SuggestionType.REORGANIZE: "reorganizar",
            SuggestionType.SIMPLIFY: "simplificar",
            SuggestionType.MERGE: "combinar"
        }
        return actions.get(self.suggestion.suggestion_type, "otimizar")
    
    def _format_original_content(self) -> str:
        """Format original content for display"""
        content = f"## {self.section.title}\n\n"
        
        # Add content with proper formatting
        lines = self.section.content.split('\n')
        for line in lines:
            if line.strip():
                content += line + "\n"
        
        return content
    
    def _format_suggested_content(self) -> str:
        """Format suggested content for display"""
        content = ""
        
        for i, slide_struct in enumerate(self.suggestion.suggested_structure):
            slide_title = slide_struct.get("slide_title", f"Slide {i+1}")
            slide_content = slide_struct.get("content", [])
            
            content += f"## {slide_title}\n\n"
            
            if isinstance(slide_content, list):
                for bullet in slide_content:
                    content += f"- {bullet}\n"
            else:
                content += f"{slide_content}\n"
            
            if i < len(self.suggestion.suggested_structure) - 1:
                content += "\n---\n\n"
        
        return content
    
    def _center_window(self):
        """Center dialog on parent window"""
        self.update_idletasks()
        
        # Get parent window position and size
        parent = self.master
        parent_x = parent.winfo_x()
        parent_y = parent.winfo_y()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        # Calculate center position
        dialog_width = self.winfo_reqwidth()
        dialog_height = self.winfo_reqheight()
        
        x = parent_x + (parent_width - dialog_width) // 2
        y = parent_y + (parent_height - dialog_height) // 2
        
        self.geometry(f"+{x}+{y}")
    
    def _on_accept(self):
        """Handle accept button"""
        self.result = True
        self.destroy()
    
    def _on_reject(self):
        """Handle reject button"""
        self.result = False
        self.destroy()
    
    def _on_cancel(self):
        """Handle window close"""
        self.result = False
        self.destroy()

class SuggestionManager:
    """Manages LLM suggestions and user approval workflow"""
    
    def __init__(self, parent_window=None):
        self.parent_window = parent_window
        self.logger = logging.getLogger(__name__ + ".SuggestionManager")
        
        # Configuration
        self.auto_approve_threshold = 0.9  # Auto-approve suggestions with >90% confidence
        self.auto_approve_simple = False   # Auto-approve simple suggestions
        
    def configure(self, auto_approve_threshold: float = 0.9, auto_approve_simple: bool = False):
        """Configure suggestion approval behavior"""
        self.auto_approve_threshold = auto_approve_threshold
        self.auto_approve_simple = auto_approve_simple
        
        self.logger.debug(f"Configured: threshold={auto_approve_threshold}, auto_simple={auto_approve_simple}")
    
    def process_analysis_results(
        self, 
        analysis_results: Dict[str, LLMAnalysis],
        sections: List[SectionInfo],
        progress_callback: Optional[Callable[[str], None]] = None
    ) -> Tuple[Dict[str, bool], Dict[str, List[ProcessedSlide]]]:
        """
        Process analysis results and get user approvals
        
        Args:
            analysis_results: Results from LLM analysis
            sections: Original sections
            progress_callback: Optional progress callback
            
        Returns:
            Tuple of (approvals_dict, optimized_slides_dict)
        """
        
        approvals = {}
        optimized_slides = {}
        
        # Process each section's analysis
        for section in sections:
            section_title = section.title
            analysis = analysis_results.get(section_title)
            
            if not analysis or not analysis.success or not analysis.suggestions:
                # No analysis or suggestions - skip
                approvals[section_title] = False
                continue
            
            if progress_callback:
                progress_callback(f"Processando sugestões para: {section_title}")
            
            # Get best suggestion
            best_suggestion = analysis.get_best_suggestion()
            if not best_suggestion:
                approvals[section_title] = False
                continue
            
            # Determine if suggestion should be auto-approved
            should_auto_approve = self._should_auto_approve(best_suggestion)
            
            if should_auto_approve:
                self.logger.debug(f"Auto-approving suggestion for {section_title}")
                approvals[section_title] = True
                optimized_slides[section_title] = self._apply_suggestion(best_suggestion, section)
            else:
                # Show approval dialog
                approved = self._show_approval_dialog(best_suggestion, section)
                approvals[section_title] = approved
                
                if approved:
                    optimized_slides[section_title] = self._apply_suggestion(best_suggestion, section)
        
        approved_count = sum(1 for approved in approvals.values() if approved)
        self.logger.info(f"Processed suggestions: {approved_count}/{len(sections)} approved")
        
        return approvals, optimized_slides
    
    def _should_auto_approve(self, suggestion: LLMSuggestion) -> bool:
        """Determine if suggestion should be auto-approved"""
        
        # High confidence threshold
        if suggestion.confidence >= self.auto_approve_threshold:
            return True
        
        # Simple suggestions if enabled
        if self.auto_approve_simple:
            if (suggestion.suggestion_type == SuggestionType.SPLIT and 
                suggestion.confidence > 0.7 and
                len(suggestion.suggested_structure) <= 3):
                return True
        
        return False
    
    def _show_approval_dialog(self, suggestion: LLMSuggestion, section: SectionInfo) -> bool:
        """Show approval dialog and return user decision"""
        
        if not self.parent_window:
            # No GUI available - default to reject
            self.logger.warning("No parent window available for approval dialog - rejecting suggestion")
            return False
        
        try:
            # Create and show dialog
            dialog = SuggestionApprovalDialog(self.parent_window, suggestion, section)
            
            # Wait for dialog to complete
            self.parent_window.wait_window(dialog)
            
            # Get result
            approved = dialog.result or False
            self.logger.debug(f"User {'approved' if approved else 'rejected'} suggestion for {section.title}")
            
            return approved
            
        except Exception as e:
            self.logger.error(f"Error showing approval dialog: {e}", exc_info=True)
            return False
    
    def _apply_suggestion(self, suggestion: LLMSuggestion, section: SectionInfo) -> List[ProcessedSlide]:
        """Apply approved suggestion to create optimized slides"""
        
        slides = []
        
        try:
            for i, slide_structure in enumerate(suggestion.suggested_structure):
                slide_title = slide_structure.get("slide_title", f"{section.title} ({i+1})")
                slide_content = slide_structure.get("content", [])
                
                # Ensure content is a list
                if isinstance(slide_content, str):
                    slide_content = [slide_content]
                elif not isinstance(slide_content, list):
                    slide_content = [str(slide_content)]
                
                # Limit content and clean up
                clean_content = []
                for item in slide_content[:7]:  # Max 7 items per slide
                    if isinstance(item, str) and item.strip():
                        clean_content.append(item.strip())
                
                slide = ProcessedSlide(
                    id=f"llm_{section.title}_{i}",
                    title=slide_title,
                    content=clean_content,
                    slide_type=SlideType.CONTEUDO,
                    source_section=section.title,
                    llm_optimized=True,
                    metadata={
                        "suggestion_type": suggestion.suggestion_type.value,
                        "confidence": suggestion.confidence,
                        "reason": suggestion.reason,
                        "original_suggestion": asdict(suggestion)
                    }
                )
                
                slides.append(slide)
            
            self.logger.debug(f"Applied suggestion for {section.title}: created {len(slides)} slides")
            
        except Exception as e:
            self.logger.error(f"Error applying suggestion: {e}", exc_info=True)
            
            # Fallback: create basic slide from original content
            fallback_slide = self._create_fallback_slide(section)
            slides = [fallback_slide]
        
        return slides
    
    def _create_fallback_slide(self, section: SectionInfo) -> ProcessedSlide:
        """Create fallback slide from original section"""
        
        # Extract bullet points from content
        content_lines = []
        for line in section.content.split('\n'):
            line = line.strip()
            if line and not line.startswith('#'):
                if line.startswith(('-', '*', '+')):
                    content_lines.append(line[1:].strip())
                elif line:
                    content_lines.append(line)
        
        return ProcessedSlide(
            id=f"fallback_{section.title}",
            title=section.title,
            content=content_lines[:7],  # Limit to 7 items
            slide_type=SlideType.CONTEUDO,
            source_section=section.title,
            llm_optimized=False,
            metadata={"fallback_reason": "Suggestion application failed"}
        )
    
    def get_suggestion_summary(self, analysis_results: Dict[str, LLMAnalysis]) -> Dict[str, Any]:
        """Get summary of suggestions for reporting"""
        
        summary = {
            "total_sections": len(analysis_results),
            "sections_with_suggestions": 0,
            "high_confidence_suggestions": 0,
            "suggestion_types": {},
            "average_confidence": 0.0,
            "total_suggestions": 0
        }
        
        total_confidence = 0
        total_suggestions = 0
        
        for analysis in analysis_results.values():
            if analysis.success and analysis.suggestions:
                summary["sections_with_suggestions"] += 1
                
                for suggestion in analysis.suggestions:
                    total_suggestions += 1
                    total_confidence += suggestion.confidence
                    
                    if suggestion.confidence >= 0.8:
                        summary["high_confidence_suggestions"] += 1
                    
                    # Count suggestion types
                    suggestion_type = suggestion.suggestion_type.value
                    summary["suggestion_types"][suggestion_type] = summary["suggestion_types"].get(suggestion_type, 0) + 1
        
        summary["total_suggestions"] = total_suggestions
        if total_suggestions > 0:
            summary["average_confidence"] = total_confidence / total_suggestions
        
        return summary
    
    def batch_auto_approve_simple(self, analysis_results: Dict[str, LLMAnalysis], sections: List[SectionInfo]) -> Dict[str, List[ProcessedSlide]]:
        """Auto-approve simple, high-confidence suggestions without user interaction"""
        
        optimized_slides = {}
        
        for section in sections:
            analysis = analysis_results.get(section.title)
            
            if not analysis or not analysis.success or not analysis.suggestions:
                continue
            
            best_suggestion = analysis.get_best_suggestion()
            if not best_suggestion:
                continue
            
            # Only auto-approve simple, high-confidence suggestions
            if (best_suggestion.confidence > 0.85 and
                best_suggestion.suggestion_type == SuggestionType.SPLIT and
                len(best_suggestion.suggested_structure) <= 3):
                
                optimized_slides[section.title] = self._apply_suggestion(best_suggestion, section)
                self.logger.debug(f"Auto-approved simple suggestion for {section.title}")
        
        return optimized_slides