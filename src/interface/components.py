"""
UI Components for MD to PowerPoint Generator
Reusable CustomTkinter components for the interface
"""

import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from typing import Callable, Optional, Dict, Any
import logging
import threading
from pathlib import Path

logger = logging.getLogger(__name__)

class DropdownController:
    """Manages the audience type dropdown selection"""
    
    AUDIENCE_OPTIONS = ["Público Médico", "Público Leigo"]
    
    def __init__(self, parent, default_value: str = "Público Médico", callback: Optional[Callable] = None):
        self.parent = parent
        self.callback = callback
        self.logger = logging.getLogger(__name__ + ".DropdownController")
        
        # Create dropdown widget
        self.dropdown = ctk.CTkOptionMenu(
            parent,
            values=self.AUDIENCE_OPTIONS,
            command=self._on_selection_changed,
            width=200,
            height=32
        )
        self.dropdown.set(default_value)
        
    def _on_selection_changed(self, value: str):
        """Handle dropdown selection change"""
        self.logger.debug(f"Audience type changed to: {value}")
        if self.callback:
            self.callback(value)
    
    def get_value(self) -> str:
        """Get current selected value"""
        return self.dropdown.get()
    
    def set_value(self, value: str):
        """Set dropdown value"""
        if value in self.AUDIENCE_OPTIONS:
            self.dropdown.set(value)
    
    def get_audience_type(self) -> str:
        """Get audience type in format expected by backend"""
        value = self.get_value()
        return "medico" if "Médico" in value else "leigo"

class TextAreaController:
    """Manages the markdown input text area with validation"""
    
    def __init__(self, parent, validation_callback: Optional[Callable] = None):
        self.parent = parent
        self.validation_callback = validation_callback
        self.logger = logging.getLogger(__name__ + ".TextAreaController")
        self._validation_after_id = None
        
        # Create text area with scrollbar
        self.frame = ctk.CTkFrame(parent)
        
        self.textbox = ctk.CTkTextbox(
            self.frame,
            width=600,
            height=400,
            font=ctk.CTkFont(family="Consolas", size=12),
            wrap="word"
        )
        
        # Placeholder text
        self.placeholder_text = "Cole aqui o conteúdo Markdown..."
        self._show_placeholder()
        
        # Bind events
        self.textbox.bind("<KeyRelease>", self._on_text_changed)
        self.textbox.bind("<Button-1>", self._on_click)
        self.textbox.bind("<FocusIn>", self._on_focus_in)
        self.textbox.bind("<FocusOut>", self._on_focus_out)
        
        # Pack textbox
        self.textbox.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.is_placeholder = True
        self.validation_state = "pending"  # "pending", "valid", "invalid"
    
    def _show_placeholder(self):
        """Show placeholder text"""
        self.textbox.delete("1.0", tk.END)
        self.textbox.insert("1.0", self.placeholder_text)
        self.textbox.configure(text_color="gray")
        self.is_placeholder = True
    
    def _hide_placeholder(self):
        """Hide placeholder text"""
        if self.is_placeholder:
            self.textbox.delete("1.0", tk.END)
            self.textbox.configure(text_color="white")
            self.is_placeholder = False
    
    def _on_click(self, event):
        """Handle click on text area"""
        if self.is_placeholder:
            self._hide_placeholder()
    
    def _on_focus_in(self, event):
        """Handle focus in"""
        if self.is_placeholder:
            self._hide_placeholder()
    
    def _on_focus_out(self, event):
        """Handle focus out"""
        content = self.get_content()
        if not content.strip():
            self._show_placeholder()
    
    def _on_text_changed(self, event):
        """Handle text change with debounced validation"""
        if self.is_placeholder:
            return
        
        # Cancel previous validation
        if self._validation_after_id:
            self.parent.after_cancel(self._validation_after_id)
        
        # Schedule new validation after 1 second delay
        self._validation_after_id = self.parent.after(1000, self._trigger_validation)
    
    def _trigger_validation(self):
        """Trigger validation callback"""
        if self.validation_callback and not self.is_placeholder:
            content = self.get_content()
            if content.strip():
                self.validation_callback(content)
    
    def get_content(self) -> str:
        """Get text content (excluding placeholder)"""
        if self.is_placeholder:
            return ""
        return self.textbox.get("1.0", tk.END).strip()
    
    def set_content(self, content: str):
        """Set text content"""
        self._hide_placeholder()
        self.textbox.delete("1.0", tk.END)
        self.textbox.insert("1.0", content)
    
    def clear_content(self):
        """Clear content and show placeholder"""
        self._show_placeholder()
    
    def set_validation_state(self, state: str):
        """Set visual validation state"""
        self.validation_state = state
        
        # Update border color based on state
        if state == "valid":
            self.frame.configure(border_color="green", border_width=2)
        elif state == "invalid":
            self.frame.configure(border_color="red", border_width=2)
        else:  # pending
            self.frame.configure(border_color="gray", border_width=1)

class StatusController:
    """Manages status messages and feedback"""
    
    def __init__(self, parent):
        self.parent = parent
        self.logger = logging.getLogger(__name__ + ".StatusController")
        
        # Status label
        self.status_label = ctk.CTkLabel(
            parent,
            text="Aguardando conteúdo...",
            font=ctk.CTkFont(size=12),
            text_color="gray"
        )
    
    def set_status(self, message: str, status_type: str = "info"):
        """Set status message with type"""
        self.status_label.configure(text=message)
        
        # Set color based on type
        colors = {
            "info": "gray",
            "success": "green", 
            "warning": "orange",
            "error": "red"
        }
        
        color = colors.get(status_type, "gray")
        self.status_label.configure(text_color=color)
        
        self.logger.debug(f"Status updated: {message} ({status_type})")

class ProgressController:
    """Manages progress bar and progress feedback"""
    
    def __init__(self, parent):
        self.parent = parent
        self.logger = logging.getLogger(__name__ + ".ProgressController")
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            parent,
            width=400,
            height=20
        )
        self.progress_bar.set(0)
        
        # Progress label
        self.progress_label = ctk.CTkLabel(
            parent,
            text="",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        
        self.is_visible = False
        self.current_progress = 0
    
    def show(self):
        """Show progress components"""
        if not self.is_visible:
            self.progress_bar.pack(pady=(10, 5))
            self.progress_label.pack(pady=(0, 10))
            self.is_visible = True
    
    def hide(self):
        """Hide progress components"""
        if self.is_visible:
            self.progress_bar.pack_forget()
            self.progress_label.pack_forget()
            self.is_visible = False
    
    def update_progress(self, progress: float, message: str = ""):
        """Update progress value and message"""
        self.current_progress = max(0, min(1, progress))
        self.progress_bar.set(self.current_progress)
        
        if message:
            percentage = int(self.current_progress * 100)
            self.progress_label.configure(text=f"{message} - {percentage}%")
        
        self.parent.update_idletasks()
        
        self.logger.debug(f"Progress updated: {percentage}% - {message}")
    
    def reset(self):
        """Reset progress to 0"""
        self.update_progress(0, "")

class ButtonController:
    """Manages action buttons with state management"""
    
    def __init__(self, parent):
        self.parent = parent
        self.logger = logging.getLogger(__name__ + ".ButtonController")
        
        # Button frame
        self.button_frame = ctk.CTkFrame(parent)
        
        # Validate button
        self.validate_button = ctk.CTkButton(
            self.button_frame,
            text="Validar MD",
            width=120,
            height=35,
            font=ctk.CTkFont(size=12)
        )
        
        # Generate button
        self.generate_button = ctk.CTkButton(
            self.button_frame,
            text="Gerar Apresentação",
            width=160,
            height=35,
            font=ctk.CTkFont(size=12, weight="bold")
        )
        
        # Initially disabled
        self.generate_button.configure(state="disabled")
        
        # Pack buttons
        self.validate_button.pack(side="left", padx=(0, 10))
        self.generate_button.pack(side="left")
        
    def set_validate_callback(self, callback: Callable):
        """Set validation button callback"""
        self.validate_button.configure(command=callback)
    
    def set_generate_callback(self, callback: Callable):
        """Set generation button callback"""
        self.generate_button.configure(command=callback)
    
    def enable_generate(self, enabled: bool = True):
        """Enable or disable generate button"""
        state = "normal" if enabled else "disabled"
        self.generate_button.configure(state=state)
        
        self.logger.debug(f"Generate button {'enabled' if enabled else 'disabled'}")
    
    def set_processing_state(self, processing: bool):
        """Set processing state for buttons"""
        if processing:
            self.validate_button.configure(state="disabled")
            self.generate_button.configure(state="disabled", text="Gerando...")
        else:
            self.validate_button.configure(state="normal")
            self.generate_button.configure(text="Gerar Apresentação")
            # Generate button state will be set by validation

class FileController:
    """Manages file operations and path handling"""
    
    def __init__(self, parent):
        self.parent = parent
        self.logger = logging.getLogger(__name__ + ".FileController")
        self.last_save_location = Path.home() / "Documents"
    
    def get_save_location(self) -> Path:
        """Get current save location"""
        return self.last_save_location
    
    def set_save_location(self, path: Path):
        """Set save location"""
        self.last_save_location = path
        self.logger.debug(f"Save location updated: {path}")
    
    def choose_save_location(self) -> Optional[Path]:
        """Open dialog to choose save location"""
        try:
            folder = filedialog.askdirectory(
                title="Escolher local para salvar apresentações",
                initialdir=str(self.last_save_location)
            )
            
            if folder:
                path = Path(folder)
                self.set_save_location(path)
                return path
            
        except Exception as e:
            self.logger.error(f"Error choosing save location: {e}")
            messagebox.showerror("Erro", f"Erro ao escolher localização: {e}")
        
        return None
    
    def open_file_location(self, file_path: Path):
        """Open file location in system file manager"""
        try:
            import subprocess
            import platform
            
            system = platform.system()
            if system == "Windows":
                subprocess.run(["explorer", "/select,", str(file_path)])
            elif system == "Darwin":  # macOS
                subprocess.run(["open", "-R", str(file_path)])
            else:  # Linux
                subprocess.run(["xdg-open", str(file_path.parent)])
                
        except Exception as e:
            self.logger.error(f"Error opening file location: {e}")

# Utility functions for common operations
def show_error_dialog(title: str, message: str):
    """Show error dialog"""
    messagebox.showerror(title, message)

def show_info_dialog(title: str, message: str):
    """Show info dialog"""
    messagebox.showinfo(title, message)

def show_warning_dialog(title: str, message: str) -> bool:
    """Show warning dialog with OK/Cancel"""
    return messagebox.askokcancel(title, message)