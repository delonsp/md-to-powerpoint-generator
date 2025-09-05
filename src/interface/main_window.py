"""
Main Window for MD to PowerPoint Generator
CustomTkinter-based interface implementing F1 - Interface Simples
"""

import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import json
import logging
import threading
import os
from pathlib import Path
from typing import Optional, Dict, Any

from .components import (
    DropdownController, TextAreaController, StatusController,
    ProgressController, ButtonController, FileController,
    show_error_dialog, show_info_dialog, show_warning_dialog
)
from .validators import MarkdownValidator, ValidationResult
# Import F2 parser and F3 templates
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from parser.main_parser import parse_markdown_content
from templates.template_orchestrator import TemplateOrchestrator
from pptx_generator import generate_presentation

logger = logging.getLogger(__name__)

class MainWindow(ctk.CTk):
    """Main application window"""
    
    def __init__(self, debug_mode: bool = False, config_path: Optional[str] = None):
        super().__init__()
        
        self.debug_mode = debug_mode
        self.config_path = config_path
        self.logger = logging.getLogger(__name__ + ".MainWindow")
        self.validator = MarkdownValidator()
        self.template_orchestrator = TemplateOrchestrator()
        
        # Configuration
        self.config = self._load_config()
        
        # Initialize window
        self._setup_window()
        self._create_widgets()
        self._setup_layout()
        self._bind_events()
        
        # State variables
        self.current_validation_result: Optional[ValidationResult] = None
        self.is_processing = False
        
        self.logger.info("Main window initialized successfully")
        
        # Load last session data if available
        self._restore_session()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file"""
        config_dir = Path(__file__).parent.parent.parent / "config"
        config_file = config_dir / "settings.json"
        
        default_config = {
            "ui": {
                "window_width": 800,
                "window_height": 700,
                "default_audience": "Público Médico",
                "auto_validate": True
            },
            "files": {
                "last_save_location": str(Path.home() / "Documents"),
                "auto_open_files": True
            },
            "gemini": {
                "api_key": "",
                "timeout": 60000,
                "max_retries": 3,
                "enabled": False
            },
            "processing": {
                "enable_llm_analysis": False,
                "auto_approve_simple": False,
                "max_slides_per_section": 5
            }
        }
        
        try:
            if config_file.exists():
                with open(config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                # Merge with defaults
                self._merge_config(default_config, loaded_config)
                self.logger.debug("Configuration loaded from file")
            else:
                self.logger.info("Using default configuration")
        except Exception as e:
            self.logger.warning(f"Error loading config, using defaults: {e}")
        
        return default_config
    
    def _merge_config(self, default: dict, loaded: dict):
        """Recursively merge loaded config with defaults"""
        for key, value in loaded.items():
            if key in default:
                if isinstance(value, dict) and isinstance(default[key], dict):
                    self._merge_config(default[key], value)
                else:
                    default[key] = value
    
    def _save_config(self):
        """Save current configuration to file"""
        try:
            config_dir = Path(__file__).parent.parent.parent / "config"
            config_dir.mkdir(exist_ok=True)
            config_file = config_dir / "settings.json"
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
            
            self.logger.debug("Configuration saved to file")
        except Exception as e:
            self.logger.error(f"Error saving config: {e}")
    
    def _setup_window(self):
        """Setup main window properties"""
        # Window configuration
        width = self.config["ui"]["window_width"]
        height = self.config["ui"]["window_height"]
        
        self.title("MD to PowerPoint Generator")
        self.geometry(f"{width}x{height}")
        self.resizable(True, True)
        
        # Minimum size
        self.minsize(600, 500)
        
        # Center window on screen
        self.center_window()
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)  # Text area row
        
        self.logger.debug(f"Window configured: {width}x{height}")
    
    def center_window(self):
        """Center window on screen"""
        self.update_idletasks()
        
        # Get screen dimensions
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Calculate position
        x = (screen_width - self.winfo_reqwidth()) // 2
        y = (screen_height - self.winfo_reqheight()) // 2
        
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        """Create all UI widgets"""
        # Title
        self.title_label = ctk.CTkLabel(
            self,
            text="MD to PowerPoint Generator",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        
        # Subtitle
        self.subtitle_label = ctk.CTkLabel(
            self,
            text="Dr. Alain Dutra - Urologia / Medicina Funcional",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        
        # Audience selection frame
        self.audience_frame = ctk.CTkFrame(self)
        
        self.audience_label = ctk.CTkLabel(
            self.audience_frame,
            text="Público:",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        
        # Dropdown controller
        self.dropdown_controller = DropdownController(
            self.audience_frame,
            default_value=self.config["ui"]["default_audience"],
            callback=self._on_audience_changed
        )
        
        # Text area controller
        self.textarea_controller = TextAreaController(
            self,
            validation_callback=self._on_text_validation if self.config["ui"]["auto_validate"] else None
        )
        
        # Button controller
        self.button_controller = ButtonController(self)
        self.button_controller.set_validate_callback(self._on_validate_clicked)
        self.button_controller.set_generate_callback(self._on_generate_clicked)
        
        # Status controller
        self.status_controller = StatusController(self)
        
        # Progress controller
        self.progress_controller = ProgressController(self)
        
        # File controller
        self.file_controller = FileController(self)
        self.file_controller.set_save_location(Path(self.config["files"]["last_save_location"]))
        
        self.logger.debug("All widgets created successfully")
    
    def _setup_layout(self):
        """Setup widget layout"""
        # Title section
        self.title_label.grid(row=0, column=0, pady=(20, 5), sticky="ew")
        self.subtitle_label.grid(row=1, column=0, pady=(0, 20), sticky="ew")
        
        # Audience selection
        self.audience_frame.grid(row=2, column=0, padx=20, pady=(0, 10), sticky="ew")
        self.audience_frame.grid_columnconfigure(1, weight=1)
        
        self.audience_label.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.dropdown_controller.dropdown.grid(row=0, column=1, padx=(10, 10), pady=10, sticky="e")
        
        # Text area
        self.textarea_controller.frame.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")
        
        # Buttons
        self.button_controller.button_frame.grid(row=4, column=0, pady=10)
        
        # Status
        self.status_controller.status_label.grid(row=5, column=0, pady=(10, 5))
        
        # Progress (initially hidden)
        # Progress components will be shown/hidden dynamically
        
        self.logger.debug("Layout configured successfully")
    
    def _bind_events(self):
        """Bind window events"""
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
        self.bind("<Configure>", self._on_window_resize)
    
    def _restore_session(self):
        """Restore last session data"""
        try:
            # Restore audience selection
            default_audience = self.config["ui"]["default_audience"]
            self.dropdown_controller.set_value(default_audience)
            
            self.logger.debug("Session data restored")
        except Exception as e:
            self.logger.warning(f"Error restoring session: {e}")
    
    def _on_audience_changed(self, value: str):
        """Handle audience type change"""
        self.logger.debug(f"Audience changed to: {value}")
        self.config["ui"]["default_audience"] = value
        
        # Update status
        audience_type = self.dropdown_controller.get_audience_type()
        self.status_controller.set_status(f"Público selecionado: {value}")
        
        # Clear validation if needed
        if self.current_validation_result:
            self._clear_validation_state()
    
    def _on_text_validation(self, content: str):
        """Handle automatic text validation"""
        if self.is_processing:
            return
        
        self.logger.debug("Triggering automatic validation")
        self.status_controller.set_status("Validando conteúdo...", "info")
        
        # Run validation in background thread
        threading.Thread(
            target=self._validate_content,
            args=(content,),
            daemon=True
        ).start()
    
    def _on_validate_clicked(self):
        """Handle validate button click"""
        content = self.textarea_controller.get_content()
        
        if not content.strip():
            show_error_dialog("Erro", "Por favor, insira conteúdo Markdown na área de texto.")
            return
        
        self.logger.info("Manual validation requested")
        self.status_controller.set_status("Validando conteúdo...", "info")
        
        # Run validation in background thread
        threading.Thread(
            target=self._validate_content,
            args=(content,),
            daemon=True
        ).start()
    
    def _on_generate_clicked(self):
        """Handle generate button click"""
        if not self.current_validation_result or not self.current_validation_result.is_valid:
            show_error_dialog("Erro", "Conteúdo deve ser validado antes da geração.")
            return
        
        if self.is_processing:
            return
        
        content = self.textarea_controller.get_content()
        audience_type = self.dropdown_controller.get_audience_type()
        
        self.logger.info(f"Generation requested for {audience_type} audience")
        
        # Show confirmation for large presentations
        if self.current_validation_result.estimated_slides > 200:
            message = (f"Esta apresentação terá aproximadamente {self.current_validation_result.estimated_slides} slides "
                      f"e será dividida em múltiplos arquivos. Continuar?")
            if not show_warning_dialog("Apresentação Grande", message):
                return
        
        # Start generation process
        self._start_generation(content, audience_type)
    
    def _validate_content(self, content: str):
        """Validate markdown content (background thread)"""
        try:
            result = self.validator.validate_markdown(content)
            
            # Update UI on main thread
            self.after(0, self._on_validation_complete, result)
            
        except Exception as e:
            self.logger.error(f"Validation error: {e}", exc_info=True)
            self.after(0, self._on_validation_error, str(e))
    
    def _on_validation_complete(self, result: ValidationResult):
        """Handle validation completion (main thread)"""
        self.current_validation_result = result
        
        if result.is_valid:
            self.status_controller.set_status(
                f"Conteúdo válido - {result.estimated_slides} slides estimados",
                "success"
            )
            self.textarea_controller.set_validation_state("valid")
            self.button_controller.enable_generate(True)
            
            # Show warnings if any
            if result.warnings:
                warning_msg = "\\n".join(result.warnings[:3])  # Show first 3 warnings
                self.logger.warning(f"Validation warnings: {warning_msg}")
                
        else:
            error_msg = "\\n".join(result.errors[:2])  # Show first 2 errors
            self.status_controller.set_status(f"Erro na validação: {error_msg}", "error")
            self.textarea_controller.set_validation_state("invalid")
            self.button_controller.enable_generate(False)
        
        self.logger.debug(f"Validation result: valid={result.is_valid}, slides={result.estimated_slides}")
    
    def _on_validation_error(self, error_message: str):
        """Handle validation error (main thread)"""
        self.status_controller.set_status(f"Erro interno: {error_message}", "error")
        self.textarea_controller.set_validation_state("invalid")
        self.button_controller.enable_generate(False)
    
    def _clear_validation_state(self):
        """Clear current validation state"""
        self.current_validation_result = None
        self.textarea_controller.set_validation_state("pending")
        self.button_controller.enable_generate(False)
        self.status_controller.set_status("Aguardando conteúdo...", "info")
    
    def _start_generation(self, content: str, audience_type: str):
        """Start presentation generation process"""
        self.is_processing = True
        self.button_controller.set_processing_state(True)
        self.progress_controller.show()
        self.progress_controller.update_progress(0.1, "Iniciando geração...")
        
        self.logger.info("Starting presentation generation")
        
        # Run generation in background thread
        threading.Thread(
            target=self._generate_presentation,
            args=(content, audience_type),
            daemon=True
        ).start()
    
    def _generate_presentation(self, content: str, audience_type: str):
        """Generate presentation (background thread)"""
        try:
            self.logger.info(f"Starting F2 parsing for {audience_type} audience")
            
            # Check if LLM analysis is enabled and API key is available
            enable_llm = self.config["processing"]["enable_llm_analysis"]
            gemini_api_key = os.getenv("GEMINI_API_KEY") or self.config["gemini"]["api_key"]
            
            if enable_llm and not gemini_api_key:
                self.logger.warning("LLM analysis requested but no API key configured in .env or settings")
                enable_llm = False
            elif gemini_api_key:
                self.logger.info("Gemini API key loaded from environment variables")
            
            # Create progress callback
            def update_progress(progress: float, message: str):
                self.after(0, self.progress_controller.update_progress, progress, message)
            
            # Parse content using F2
            parser_output = parse_markdown_content(
                content=content,
                template_type=audience_type,
                enable_llm=enable_llm,
                gemini_api_key=gemini_api_key,
                progress_callback=update_progress,
                parent_window=self
            )
            
            if not parser_output.success:
                raise Exception(parser_output.error_message or "Parsing failed")
            
            # F3: Apply templates using template orchestrator
            update_progress(0.7, "Aplicando templates...")
            
            # Determine template type from audience
            template_type = "medico" if "médico" in audience_type.lower() else "leigo"
            
            # Apply templates to create formatted slides
            template_application = self.template_orchestrator.process_presentation(
                parser_output=parser_output,
                template_type=template_type
            )
            
            if not template_application.formatted_slides:
                raise Exception("Failed to apply templates to slides")
            
            # F4: Generate PPTX files
            update_progress(0.85, "Gerando arquivos PPTX...")
            
            # Create progress callback for F4
            def f4_progress_callback(progress):
                # Convert F4 progress to F2 progress format
                f4_percentage = 0.85 + (progress.get_percentage() / 100.0) * 0.15
                phase_message = f"PPTX: {progress.current_phase}"
                if progress.current_slide > 0:
                    phase_message += f" ({progress.current_slide}/{progress.total_slides})"
                update_progress(f4_percentage, phase_message)
            
            # Set output path to user's save location
            output_path = Path(self.file_manager.get_save_location())
            
            # Generate PPTX files
            pptx_result = generate_presentation(
                template_application=template_application,
                output_path=output_path,
                auto_open=True,
                progress_callback=f4_progress_callback
            )
            
            if not pptx_result.success:
                error_msg = "PPTX generation failed"
                if pptx_result.errors:
                    error_msg += f": {pptx_result.errors[0].error_message}"
                raise Exception(error_msg)
            
            # Complete with metadata from PPTX generation
            generated_files = [f.filename for f in pptx_result.files]
            slides_count = pptx_result.total_slides
            llm_optimizations = parser_output.metadata.llm_optimizations
            processing_time = parser_output.metadata.processing_time + pptx_result.processing_time
            template_used = pptx_result.templates_applied
            
            self.logger.info(f"Complete processing: {len(generated_files)} files, {slides_count} slides, {llm_optimizations} LLM optimizations, template: {template_used}, time: {processing_time:.2f}s")
            
            # Create extended metadata
            extended_metadata = {
                "total_slides": slides_count,
                "files_generated": len(generated_files),
                "llm_optimizations": llm_optimizations,
                "processing_time": processing_time,
                "template_used": template_used,
                "template_warnings": len(template_application.warnings),
                "pptx_warnings": len(pptx_result.warnings),
                "audience_type": audience_type,
                "division_applied": pptx_result.division_applied
            }
            
            # Report success
            self.after(0, self._on_generation_complete, generated_files, extended_metadata)
            
        except Exception as e:
            self.logger.error(f"Generation error: {e}", exc_info=True)
            self.after(0, self._on_generation_error, str(e))
    
    def _on_generation_complete(self, generated_files: list, metadata=None):
        """Handle generation completion (main thread)"""
        self.is_processing = False
        self.button_controller.set_processing_state(False)
        self.progress_controller.update_progress(1.0, "Concluído!")
        
        # Create success message with metadata
        files_text = "\\n".join([f"• {f}" for f in generated_files])
        message = f"Apresentação gerada com sucesso!\\n\\nArquivos criados:\\n{files_text}"
        
        if metadata:
            message += f"\\n\\nDetalhes do processamento:"
            if isinstance(metadata, dict):
                message += f"\\n• Total de slides: {metadata.get('total_slides', 'N/A')}"
                message += f"\\n• Arquivos gerados: {metadata.get('files_generated', 1)}"
                message += f"\\n• Template aplicado: {metadata.get('template_used', 'N/A')}"
                message += f"\\n• Público: {metadata.get('audience_type', 'N/A')}"
                message += f"\\n• Otimizações LLM: {metadata.get('llm_optimizations', 0)}"
                message += f"\\n• Tempo de processamento: {metadata.get('processing_time', 0):.1f}s"
                if metadata.get('division_applied', False):
                    message += f"\\n• Apresentação dividida automaticamente"
                if metadata.get('template_warnings', 0) > 0:
                    message += f"\\n• Avisos do template: {metadata['template_warnings']}"
                if metadata.get('pptx_warnings', 0) > 0:
                    message += f"\\n• Avisos PPTX: {metadata['pptx_warnings']}"
            else:
                # Legacy metadata object format
                message += f"\\n• Total de slides: {metadata.total_slides}"
                message += f"\\n• Otimizações LLM: {metadata.llm_optimizations}"
                message += f"\\n• Tempo de processamento: {metadata.processing_time:.1f}s"
                if hasattr(metadata, 'fallback_used') and metadata.fallback_used:
                    message += "\\n• Parser básico utilizado (LLM indisponível)"
                if hasattr(metadata, 'gemini_tokens_used') and metadata.gemini_tokens_used > 0:
                    message += f"\\n• Tokens Gemini utilizados: {metadata.gemini_tokens_used}"
        
        message += f"\\n\\nLocalização: {self.file_controller.get_save_location()}"
        
        show_info_dialog("Sucesso", message)
        
        # Clear content for next use
        self.textarea_controller.clear_content()
        self._clear_validation_state()
        
        # Hide progress after delay
        self.after(3000, self.progress_controller.hide)
        
        self.logger.info(f"Generation completed successfully: {len(generated_files)} files")
    
    def _on_generation_error(self, error_message: str):
        """Handle generation error (main thread)"""
        self.is_processing = False
        self.button_controller.set_processing_state(False)
        self.progress_controller.hide()
        
        show_error_dialog("Erro na Geração", f"Erro durante a geração:\\n{error_message}")
        
        self.status_controller.set_status("Erro na geração da apresentação", "error")
    
    def _on_window_resize(self, event):
        """Handle window resize"""
        if event.widget == self:
            # Update config with new size
            self.config["ui"]["window_width"] = self.winfo_width()
            self.config["ui"]["window_height"] = self.winfo_height()
    
    def _on_closing(self):
        """Handle window closing"""
        self.logger.info("Application closing")
        
        # Save configuration
        self._save_config()
        
        # Stop any running processes
        if self.is_processing:
            if messagebox.askokcancel("Sair", "Geração em andamento. Deseja realmente sair?"):
                self.destroy()
        else:
            self.destroy()

if __name__ == "__main__":
    # Test the interface
    app = MainWindow(debug_mode=True)
    app.mainloop()