"""
Main PPTX Orchestrator for F4 - Geração PPTX
Integrates F4 with F1, F2, and F3 systems
"""

import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Optional, Callable

# Import F3 models
import sys
sys.path.append(str(Path(__file__).parent.parent))
from templates.models import TemplateApplication

# Import F4 components
from .models import (
    PPTXGenerationConfig, GenerationSettings, GenerationResult,
    GenerationProgress, DivisionStrategy, ProgressCallback
)
from .pptx_generator import PPTXGenerator

logger = logging.getLogger(__name__)

class PPTXOrchestrator:
    """Main orchestrator for PPTX generation workflow"""
    
    def __init__(self, output_path: Optional[Path] = None):
        self.logger = logging.getLogger(__name__ + ".PPTXOrchestrator")
        
        # Default output path
        if output_path is None:
            output_path = Path.home() / "Documents" / "Apresentacoes"
        
        self.default_output_path = Path(output_path)
        
        self.logger.info("PPTX Orchestrator initialized")
    
    def generate_pptx_from_templates(
        self,
        template_application: TemplateApplication,
        output_path: Optional[Path] = None,
        auto_open: bool = True,
        max_slides_per_file: int = 100,
        progress_callback: Optional[ProgressCallback] = None
    ) -> GenerationResult:
        """
        Complete workflow: F3 Template Application → PPTX Files
        
        Args:
            template_application: Output from F3 template system
            output_path: Where to save PPTX files (optional)
            auto_open: Whether to automatically open generated files
            max_slides_per_file: Maximum slides per PPTX file
            progress_callback: Optional callback for progress updates
            
        Returns:
            GenerationResult with files and metadata
        """
        
        self.logger.info("Starting complete PPTX generation workflow")
        
        try:
            # Use provided output path or default
            if output_path is None:
                output_path = self.default_output_path
            
            # Create configuration
            config = self._create_generation_config(
                output_path=output_path,
                auto_open=auto_open,
                max_slides_per_file=max_slides_per_file
            )
            
            # Create generator
            generator = PPTXGenerator(config)
            
            # Generate PPTX files
            result = generator.generate_presentation(
                template_application=template_application,
                progress_callback=progress_callback
            )
            
            # Log results
            if result.success:
                self.logger.info(
                    f"PPTX generation successful: {result.get_total_files()} files, "
                    f"{result.total_slides} slides, {result.processing_time:.2f}s"
                )
            else:
                self.logger.error(
                    f"PPTX generation failed: {len(result.errors)} errors"
                )
            
            # Cleanup
            generator.cleanup()
            
            return result
            
        except Exception as e:
            self.logger.error(f"PPTX orchestration failed: {e}", exc_info=True)
            return GenerationResult(
                success=False,
                processing_time=0.0,
                templates_applied="Unknown",
                errors=[]
            )
    
    def _create_generation_config(
        self,
        output_path: Path,
        auto_open: bool,
        max_slides_per_file: int
    ) -> PPTXGenerationConfig:
        """Create generation configuration"""
        
        # Generate timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create settings
        settings = GenerationSettings(
            output_path=output_path,
            timestamp=timestamp,
            auto_open=auto_open,
            max_slides_per_file=max_slides_per_file,
            filename_prefix="MedFunc"
        )
        
        # Create full configuration
        config = PPTXGenerationConfig(
            settings=settings,
            division_strategy=DivisionStrategy.INTELLIGENT
        )
        
        return config
    
    def preview_generation(
        self,
        template_application: TemplateApplication,
        max_slides_per_file: int = 100
    ) -> dict:
        """
        Preview what the generation would produce
        
        Args:
            template_application: Output from F3 template system
            max_slides_per_file: Maximum slides per file
            
        Returns:
            Preview information dictionary
        """
        
        try:
            total_slides = len(template_application.formatted_slides)
            needs_division = total_slides > max_slides_per_file
            
            if needs_division:
                estimated_files = (total_slides + max_slides_per_file - 1) // max_slides_per_file
            else:
                estimated_files = 1
            
            # Estimate file sizes
            estimated_size_per_file = self._estimate_file_size(total_slides // estimated_files)
            total_estimated_size = estimated_size_per_file * estimated_files
            
            preview = {
                "total_slides": total_slides,
                "estimated_files": estimated_files,
                "needs_division": needs_division,
                "max_slides_per_file": max_slides_per_file,
                "template_used": template_application.template_used.name,
                "estimated_size_mb": round(total_estimated_size / (1024 * 1024), 1),
                "estimated_processing_time_seconds": self._estimate_processing_time(total_slides),
                "slide_types": self._analyze_slide_types(template_application.formatted_slides),
                "has_references": self._has_references(template_application.formatted_slides),
                "has_images": self._has_images(template_application.formatted_slides)
            }
            
            self.logger.info(f"Generation preview: {total_slides} slides → {estimated_files} files")
            return preview
            
        except Exception as e:
            self.logger.error(f"Error creating preview: {e}")
            return {"error": str(e)}
    
    def _estimate_file_size(self, slide_count: int) -> int:
        """Estimate file size for given slide count"""
        
        # Base size + per slide estimation
        base_size = 50 * 1024  # 50KB
        per_slide_size = 15 * 1024  # 15KB per slide
        
        return base_size + (slide_count * per_slide_size)
    
    def _estimate_processing_time(self, slide_count: int) -> float:
        """Estimate processing time for given slide count"""
        
        # Base time + per slide time
        base_time = 2.0  # 2 seconds base
        per_slide_time = 0.1  # 0.1 seconds per slide
        
        return base_time + (slide_count * per_slide_time)
    
    def _analyze_slide_types(self, slides: list) -> dict:
        """Analyze slide types distribution"""
        
        type_counts = {}
        
        for slide in slides:
            slide_type = slide.slide_type
            type_counts[slide_type] = type_counts.get(slide_type, 0) + 1
        
        return type_counts
    
    def _has_references(self, slides: list) -> bool:
        """Check if presentation has reference slides"""
        
        return any(slide.slide_type == "referencias" for slide in slides)
    
    def _has_images(self, slides: list) -> bool:
        """Check if presentation has image placeholders"""
        
        for slide in slides:
            for element in slide.content:
                if element.element_type == "image":
                    return True
        
        return False
    
    def validate_system_requirements(self) -> dict:
        """
        Validate system requirements for PPTX generation
        
        Returns:
            Dictionary with validation results
        """
        
        try:
            results = {
                "python_pptx_available": False,
                "output_directory_writable": False,
                "powerpoint_available": False,
                "sufficient_memory": False,
                "sufficient_disk_space": False,
                "overall_status": "unknown"
            }
            
            # Check python-pptx
            try:
                import pptx
                results["python_pptx_available"] = True
                results["python_pptx_version"] = pptx.__version__
            except ImportError:
                pass
            
            # Check output directory
            try:
                self.default_output_path.mkdir(parents=True, exist_ok=True)
                test_file = self.default_output_path / "test_write.tmp"
                test_file.write_text("test")
                test_file.unlink()
                results["output_directory_writable"] = True
            except Exception:
                pass
            
            # Check PowerPoint availability (basic check)
            try:
                import platform
                system = platform.system()
                
                if system in ["Windows", "Darwin"]:
                    results["powerpoint_available"] = True  # Assume available
                else:
                    results["powerpoint_available"] = False  # Linux - less likely
                    
            except Exception:
                pass
            
            # Check memory (rough estimate)
            try:
                import psutil
                available_memory_gb = psutil.virtual_memory().available / (1024**3)
                results["sufficient_memory"] = available_memory_gb >= 2.0
                results["available_memory_gb"] = round(available_memory_gb, 1)
            except ImportError:
                results["sufficient_memory"] = True  # Assume OK if can't check
            
            # Check disk space
            try:
                import shutil
                _, _, free_bytes = shutil.disk_usage(self.default_output_path)
                free_gb = free_bytes / (1024**3)
                results["sufficient_disk_space"] = free_gb >= 1.0
                results["available_disk_space_gb"] = round(free_gb, 1)
            except Exception:
                results["sufficient_disk_space"] = True  # Assume OK if can't check
            
            # Overall status
            required_checks = [
                results["python_pptx_available"],
                results["output_directory_writable"],
                results["sufficient_memory"],
                results["sufficient_disk_space"]
            ]
            
            if all(required_checks):
                results["overall_status"] = "ready"
            elif any(required_checks):
                results["overall_status"] = "partial"
            else:
                results["overall_status"] = "not_ready"
            
            self.logger.info(f"System validation: {results['overall_status']}")
            return results
            
        except Exception as e:
            self.logger.error(f"Error validating system requirements: {e}")
            return {
                "overall_status": "error",
                "error_message": str(e)
            }
    
    def get_default_settings(self) -> dict:
        """Get default generation settings"""
        
        return {
            "output_path": str(self.default_output_path),
            "auto_open": True,
            "max_slides_per_file": 100,
            "filename_prefix": "MedFunc",
            "create_backup": False,
            "division_strategy": "intelligent"
        }
    
    def update_default_output_path(self, new_path: Path):
        """Update the default output path"""
        
        self.default_output_path = Path(new_path)
        self.logger.info(f"Default output path updated: {new_path}")

# Create a convenience function for the main interface
def generate_presentation(
    template_application: TemplateApplication,
    output_path: Optional[Path] = None,
    progress_callback: Optional[Callable] = None,
    **kwargs
) -> GenerationResult:
    """
    Convenience function to generate PPTX from template application
    
    Args:
        template_application: F3 template application result
        output_path: Where to save files (optional)
        progress_callback: Progress updates callback (optional)
        **kwargs: Additional generation options
        
    Returns:
        GenerationResult
    """
    
    orchestrator = PPTXOrchestrator(output_path)
    
    return orchestrator.generate_pptx_from_templates(
        template_application=template_application,
        output_path=output_path,
        progress_callback=progress_callback,
        **kwargs
    )