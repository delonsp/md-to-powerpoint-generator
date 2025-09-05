"""
File Manager for F4 - Geração PPTX
Handles file operations, naming, saving, and opening
"""

import logging
import os
import subprocess
import platform
from datetime import datetime
from pathlib import Path
from typing import Optional
import shutil

# python-pptx imports
from pptx import Presentation

# Import F4 models
from .models import PPTXGenerationConfig, GeneratedFile

logger = logging.getLogger(__name__)

class FileManager:
    """Manages file operations for PPTX generation"""
    
    def __init__(self, config: PPTXGenerationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__ + ".FileManager")
        
        # Ensure output directory exists
        self.config.settings.output_path.mkdir(parents=True, exist_ok=True)
    
    def save_presentation(
        self,
        presentation: Presentation,
        template_name: str,
        part_number: Optional[int] = None
    ) -> GeneratedFile:
        """
        Save a presentation to disk
        
        Args:
            presentation: PowerPoint presentation to save
            template_name: Name of the template used
            part_number: Optional part number for divided presentations
            
        Returns:
            GeneratedFile with metadata
        """
        
        try:
            # Generate filename
            filename = self._generate_filename(template_name, part_number)
            full_path = self.config.settings.output_path / filename
            
            self.logger.info(f"Saving presentation: {filename}")
            
            # Save the presentation
            presentation.save(str(full_path))
            
            # Get file info
            file_size = full_path.stat().st_size
            slide_count = len(presentation.slides)
            
            # Create GeneratedFile object
            generated_file = GeneratedFile(
                filename=filename,
                full_path=full_path,
                slide_range=(1, slide_count),
                slide_count=slide_count,
                file_size=file_size,
                creation_time=datetime.now().timestamp()
            )
            
            self.logger.info(f"Saved successfully: {filename} ({file_size:,} bytes, {slide_count} slides)")
            return generated_file
            
        except Exception as e:
            self.logger.error(f"Error saving presentation: {e}", exc_info=True)
            raise
    
    def _generate_filename(self, template_name: str, part_number: Optional[int] = None) -> str:
        """Generate a timestamped filename for the presentation"""
        
        # Get timestamp
        timestamp = self.config.settings.timestamp
        
        # Get template type for filename
        template_type = "Medico" if "médico" in template_name.lower() else "Leigo"
        
        # Base filename
        base_name = f"{self.config.settings.filename_prefix}_{template_type}_{timestamp}"
        
        # Add part number if specified
        if part_number is not None:
            base_name += f"_Parte{part_number}"
        
        return f"{base_name}.pptx"
    
    def open_file(self, file_path: Path) -> bool:
        """
        Open a PowerPoint file using the system default application
        
        Args:
            file_path: Path to the PPTX file to open
            
        Returns:
            True if file was opened successfully, False otherwise
        """
        
        try:
            if not file_path.exists():
                self.logger.error(f"File does not exist: {file_path}")
                return False
            
            self.logger.info(f"Opening file: {file_path.name}")
            
            # Platform-specific file opening
            system = platform.system()
            
            if system == "Windows":
                os.startfile(str(file_path))
            elif system == "Darwin":  # macOS
                subprocess.run(["open", str(file_path)], check=True)
            else:  # Linux and others
                subprocess.run(["xdg-open", str(file_path)], check=True)
            
            self.logger.info(f"File opened successfully: {file_path.name}")
            return True
            
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Error opening file with system command: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error opening file: {e}", exc_info=True)
            return False
    
    def open_multiple_files(self, file_paths: list[Path]) -> dict[str, bool]:
        """
        Open multiple PowerPoint files
        
        Args:
            file_paths: List of paths to PPTX files to open
            
        Returns:
            Dictionary mapping filename to success status
        """
        
        results = {}
        
        for file_path in file_paths:
            try:
                success = self.open_file(file_path)
                results[file_path.name] = success
                
                # Small delay between openings to avoid overwhelming the system
                import time
                time.sleep(0.5)
                
            except Exception as e:
                self.logger.error(f"Error opening file {file_path.name}: {e}")
                results[file_path.name] = False
        
        successful_opens = sum(1 for success in results.values() if success)
        self.logger.info(f"Opened {successful_opens}/{len(file_paths)} files successfully")
        
        return results
    
    def create_backup(self, file_path: Path) -> Optional[Path]:
        """
        Create a backup copy of a file
        
        Args:
            file_path: Path to the file to backup
            
        Returns:
            Path to backup file if successful, None otherwise
        """
        
        if not self.config.settings.create_backup:
            return None
        
        try:
            if not file_path.exists():
                return None
            
            # Generate backup filename
            backup_name = f"{file_path.stem}_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}{file_path.suffix}"
            backup_path = file_path.parent / backup_name
            
            # Create backup
            shutil.copy2(file_path, backup_path)
            
            self.logger.info(f"Backup created: {backup_name}")
            return backup_path
            
        except Exception as e:
            self.logger.error(f"Error creating backup: {e}")
            return None
    
    def cleanup_temp_files(self) -> bool:
        """
        Clean up temporary files created during generation
        
        Returns:
            True if cleanup was successful
        """
        
        try:
            temp_dir = self.config.settings.output_path / "temp"
            
            if temp_dir.exists():
                shutil.rmtree(temp_dir)
                self.logger.info("Temporary files cleaned up")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error cleaning up temp files: {e}")
            return False
    
    def validate_output_directory(self) -> bool:
        """
        Validate that the output directory is writable
        
        Returns:
            True if directory is valid and writable
        """
        
        try:
            output_path = self.config.settings.output_path
            
            # Check if directory exists
            if not output_path.exists():
                output_path.mkdir(parents=True, exist_ok=True)
            
            # Test write access
            test_file = output_path / "test_write_access.tmp"
            test_file.write_text("test")
            test_file.unlink()  # Delete test file
            
            self.logger.debug(f"Output directory validated: {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Output directory validation failed: {e}")
            return False
    
    def get_available_space(self) -> int:
        """
        Get available disk space in the output directory
        
        Returns:
            Available space in bytes
        """
        
        try:
            stat = shutil.disk_usage(self.config.settings.output_path)
            return stat.free
            
        except Exception as e:
            self.logger.error(f"Error getting available space: {e}")
            return 0
    
    def estimate_file_size(self, slide_count: int) -> int:
        """
        Estimate the file size for a given number of slides
        
        Args:
            slide_count: Number of slides
            
        Returns:
            Estimated file size in bytes
        """
        
        # Rough estimation: base size + per-slide size
        base_size = 50 * 1024  # 50KB base
        per_slide_size = 15 * 1024  # 15KB per slide average
        
        estimated_size = base_size + (slide_count * per_slide_size)
        
        # Add some padding for safety
        return int(estimated_size * 1.2)
    
    def check_powerpoint_availability(self) -> bool:
        """
        Check if PowerPoint or compatible application is available
        
        Returns:
            True if PowerPoint is likely available
        """
        
        try:
            system = platform.system()
            
            if system == "Windows":
                # Check for PowerPoint in common locations
                common_paths = [
                    "C:\\Program Files\\Microsoft Office\\root\\Office16\\POWERPNT.EXE",
                    "C:\\Program Files (x86)\\Microsoft Office\\root\\Office16\\POWERPNT.EXE",
                    "C:\\Program Files\\Microsoft Office\\Office16\\POWERPNT.EXE",
                    "C:\\Program Files (x86)\\Microsoft Office\\Office16\\POWERPNT.EXE"
                ]
                
                for path in common_paths:
                    if Path(path).exists():
                        return True
                        
            elif system == "Darwin":  # macOS
                # Check for PowerPoint or Keynote
                result = subprocess.run(
                    ["mdfind", "kMDItemKind == 'Application' && kMDItemDisplayName == '*PowerPoint*'"],
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0 and result.stdout.strip():
                    return True
                
                # Check for Keynote as fallback
                keynote_path = "/Applications/Keynote.app"
                if Path(keynote_path).exists():
                    return True
            
            # Generic check - try to get file associations
            return True  # Assume available if we can't check
            
        except Exception as e:
            self.logger.debug(f"Error checking PowerPoint availability: {e}")
            return True  # Assume available on error
    
    def get_file_info(self, file_path: Path) -> dict:
        """
        Get detailed information about a generated file
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dictionary with file information
        """
        
        try:
            if not file_path.exists():
                return {"error": "File does not exist"}
            
            stat = file_path.stat()
            
            return {
                "filename": file_path.name,
                "size": stat.st_size,
                "size_mb": round(stat.st_size / (1024 * 1024), 2),
                "created": datetime.fromtimestamp(stat.st_ctime),
                "modified": datetime.fromtimestamp(stat.st_mtime),
                "path": str(file_path.absolute())
            }
            
        except Exception as e:
            return {"error": str(e)}