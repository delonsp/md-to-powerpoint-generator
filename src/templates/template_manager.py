"""
Template Manager for F3 - Templates Diferenciados
Handles template loading, validation, and management
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Union, Any
from dataclasses import asdict

from .models import (
    TemplateConfig, TemplateType, ColorConfig, FontConfig, LayoutConfig,
    MarginConfig, SlideLayoutConfig, SlideTitleConfig, BulletStyle, AlignmentType,
    TemplateValidationResult, TemplateValidationError
)

logger = logging.getLogger(__name__)

class TemplateManager:
    """Manages template configurations and operations"""
    
    def __init__(self, config_path: Optional[Path] = None):
        self.logger = logging.getLogger(__name__ + ".TemplateManager")
        
        # Default config path
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config"
        
        self.config_path = Path(config_path)
        self.templates_file = self.config_path / "templates.json"
        self.settings_file = self.config_path / "settings.json"
        self.templates_dir = Path(__file__).parent.parent.parent / "templates"
        
        # Template cache
        self._templates: Dict[str, TemplateConfig] = {}
        self._loaded = False
        
        # Load templates
        self._load_templates()
    
    def _load_templates(self):
        """Load templates from configuration files"""
        try:
            self.logger.debug("Loading templates from configuration")
            
            # Load from individual template files first
            if self.templates_dir.exists():
                self._load_from_template_files()
            
            # Load from templates.json if no individual files
            elif self.templates_file.exists():
                self._load_from_templates_json()
            
            # Fallback to settings.json if templates.json not found
            elif self.settings_file.exists():
                self._load_from_settings_json()
            
            # Create default templates if nothing loaded
            if not self._templates:
                self.logger.warning("No templates found, creating defaults")
                self._create_default_templates()
            
            self._loaded = True
            self.logger.info(f"Loaded {len(self._templates)} templates")
            
        except Exception as e:
            self.logger.error(f"Error loading templates: {e}")
            self._create_default_templates()
            self._loaded = True
    
    def _load_from_templates_json(self):
        """Load templates from templates.json"""
        try:
            with open(self.templates_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Parse template configurations
            for template_id in ['medico', 'leigo']:
                if template_id in data:
                    template_config = self._parse_template_config(template_id, data[template_id])
                    if template_config:
                        self._templates[template_id] = template_config
            
            self.logger.debug(f"Loaded templates from {self.templates_file}")
            
        except Exception as e:
            self.logger.error(f"Error loading from templates.json: {e}")
            raise
    
    def _load_from_settings_json(self):
        """Load templates from settings.json (fallback)"""
        try:
            with open(self.settings_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            templates_data = data.get('templates', {})
            
            for template_id in ['medico', 'leigo']:
                if template_id in templates_data:
                    template_config = self._parse_template_config(template_id, templates_data[template_id])
                    if template_config:
                        self._templates[template_id] = template_config
            
            self.logger.debug(f"Loaded templates from {self.settings_file}")
            
        except Exception as e:
            self.logger.error(f"Error loading from settings.json: {e}")
            raise
    
    def _load_from_template_files(self):
        """Load templates from individual .json files in templates directory"""
        try:
            template_files = list(self.templates_dir.glob("*.json"))
            self.logger.debug(f"Found {len(template_files)} template files")
            
            for template_file in template_files:
                try:
                    with open(template_file, 'r', encoding='utf-8') as f:
                        template_data = json.load(f)
                    
                    template_id = template_data.get('id', template_file.stem)
                    template_config = self._parse_template_config(template_id, template_data)
                    
                    if template_config:
                        self._templates[template_id] = template_config
                        self.logger.debug(f"Loaded template: {template_id} from {template_file.name}")
                        
                except Exception as e:
                    self.logger.error(f"Error loading template file {template_file}: {e}")
                    continue
            
            self.logger.info(f"Loaded {len(self._templates)} templates from template files")
            
        except Exception as e:
            self.logger.error(f"Error loading from template files: {e}")
            raise
    
    def _parse_template_config(self, template_id: str, data: Dict) -> Optional[TemplateConfig]:
        """Parse template configuration from JSON data"""
        try:
            # Basic info
            template_config = TemplateConfig(
                id=template_id,
                name=data.get('name', f'Template {template_id.title()}'),
                description=data.get('description', '')
            )
            
            # Colors
            if 'colors' in data:
                colors_data = data['colors']
                template_config.colors = ColorConfig(
                    primary=colors_data.get('primary', '#1f3a5f'),
                    secondary=colors_data.get('secondary', '#2c3e50'),
                    background=colors_data.get('background', '#ffffff'),
                    text=colors_data.get('text', '#2c3e50'),
                    accent=colors_data.get('accent', '#3498db'),
                    border=colors_data.get('border', '#bdc3c7'),
                    success=colors_data.get('success', '#27ae60'),
                    warning=colors_data.get('warning', '#f39c12'),
                    error=colors_data.get('error', '#e74c3c')
                )
            
            # Fonts
            if 'fonts' in data:
                fonts_data = data['fonts']
                template_config.fonts = {}
                
                for font_name, font_data in fonts_data.items():
                    template_config.fonts[font_name] = FontConfig(
                        family=font_data.get('family', 'Calibri'),
                        size=font_data.get('size', 20),
                        bold=font_data.get('bold', False),
                        italic=font_data.get('italic', False),
                        color=font_data.get('color', '#2c3e50')
                    )
            
            # Layout
            if 'layout' in data:
                layout_data = data['layout']
                margins_data = layout_data.get('margins', {})
                
                template_config.layout = LayoutConfig(
                    margins=MarginConfig(
                        top=margins_data.get('top', 40),
                        bottom=margins_data.get('bottom', 40),
                        left=margins_data.get('left', 60),
                        right=margins_data.get('right', 60)
                    ),
                    spacing=layout_data.get('spacing', 12),
                    bullet_style=BulletStyle(layout_data.get('bullet_style', 'circle')),
                    header_alignment=AlignmentType(layout_data.get('header_alignment', 'left')),
                    image_alignment=AlignmentType(layout_data.get('image_alignment', 'center'))
                )
            
            # Slide title
            if 'slide_title' in data:
                title_data = data['slide_title']
                template_config.slide_title = SlideTitleConfig(
                    doctor_name=title_data.get('doctor_name', 'Dr. Alain Dutra'),
                    specialty=title_data.get('specialty', 'Urologia / Medicina Funcional'),
                    subtitle=title_data.get('subtitle', '')
                )
            
            # Slide layouts
            if 'slide_layouts' in data:
                layouts_data = data['slide_layouts']
                template_config.slide_layouts = {}
                
                for layout_name, layout_data in layouts_data.items():
                    template_config.slide_layouts[layout_name] = SlideLayoutConfig(
                        background_color=layout_data.get('background_color', '#ffffff'),
                        title_position=AlignmentType(layout_data.get('title_position', 'center')),
                        subtitle_position=AlignmentType(layout_data.get('subtitle_position', 'center')),
                        header_position=layout_data.get('header_position', 'top'),
                        content_alignment=AlignmentType(layout_data.get('content_alignment', 'left')),
                        image_max_width=layout_data.get('image_max_width', 600),
                        image_max_height=layout_data.get('image_max_height', 400),
                        font_size=layout_data.get('font_size', 20),
                        line_spacing=layout_data.get('line_spacing', 1.2)
                    )
            
            # Ensure required elements exist (calls __post_init__)
            template_config.__post_init__()
            
            return template_config
            
        except Exception as e:
            self.logger.error(f"Error parsing template {template_id}: {e}")
            return None
    
    def _create_default_templates(self):
        """Create default templates when no configuration is found"""
        self.logger.info("Creating default templates")
        
        # Medical template
        medico_template = TemplateConfig(
            id="medico",
            name="Público Médico - Profissional",
            description="Design profissional para apresentações médicas e congressos"
        )
        
        medico_template.colors = ColorConfig(
            primary="#1f3a5f",
            secondary="#2c3e50",
            background="#ffffff",
            text="#2c3e50",
            accent="#3498db"
        )
        
        medico_template.fonts = {
            "title": FontConfig(family="Calibri Light", size=28, bold=True, color="#1f3a5f"),
            "header": FontConfig(family="Calibri", size=24, bold=True, color="#1f3a5f"),
            "body": FontConfig(family="Calibri", size=20, bold=False, color="#2c3e50"),
            "emphasis": FontConfig(family="Calibri", size=20, bold=True, color="#1f3a5f")
        }
        
        # Lay template
        leigo_template = TemplateConfig(
            id="leigo",
            name="Público Leigo - Acessível",
            description="Design amigável para educação de pacientes"
        )
        
        leigo_template.colors = ColorConfig(
            primary="#27ae60",
            secondary="#3498db",
            background="#f8f9fa",
            text="#2c3e50",
            accent="#e74c3c"
        )
        
        leigo_template.fonts = {
            "title": FontConfig(family="Segoe UI", size=26, bold=False, color="#27ae60"),
            "header": FontConfig(family="Segoe UI", size=22, bold=True, color="#27ae60"),
            "body": FontConfig(family="Segoe UI", size=22, bold=False, color="#2c3e50"),
            "emphasis": FontConfig(family="Segoe UI", size=22, bold=True, color="#27ae60")
        }
        
        leigo_template.slide_title.subtitle = "Informações para Pacientes"
        leigo_template.layout.bullet_style = BulletStyle.ICON
        leigo_template.layout.header_alignment = AlignmentType.CENTER
        
        # Store templates
        self._templates["medico"] = medico_template
        self._templates["leigo"] = leigo_template
    
    def get_template(self, template_type: Union[str, TemplateType]) -> Optional[TemplateConfig]:
        """Get template by type"""
        if isinstance(template_type, TemplateType):
            template_id = template_type.value
        else:
            template_id = template_type.lower()
        
        template = self._templates.get(template_id)
        if template:
            self.logger.debug(f"Retrieved template: {template_id}")
        else:
            self.logger.warning(f"Template not found: {template_id}")
        
        return template
    
    def list_templates(self) -> List[str]:
        """List available template IDs"""
        return list(self._templates.keys())
    
    def get_template_names(self) -> Dict[str, str]:
        """Get mapping of template IDs to names"""
        return {
            template_id: template.name
            for template_id, template in self._templates.items()
        }
    
    def validate_template(self, template: TemplateConfig) -> TemplateValidationResult:
        """Validate template configuration"""
        result = TemplateValidationResult(is_valid=True)
        
        # Basic validation
        if not template.id:
            result.add_error("id", "Template ID is required")
        
        if not template.name:
            result.add_error("name", "Template name is required")
        
        # Color validation
        required_colors = ['primary', 'secondary', 'background', 'text']
        for color_name in required_colors:
            color_value = getattr(template.colors, color_name, None)
            if not color_value or not self._is_valid_hex_color(color_value):
                result.add_error(f"colors.{color_name}", f"Invalid or missing color: {color_name}")
        
        # Font validation
        required_fonts = ['title', 'header', 'body']
        for font_name in required_fonts:
            if font_name not in template.fonts:
                result.add_error(f"fonts.{font_name}", f"Missing required font: {font_name}")
            else:
                font = template.fonts[font_name]
                if font.size <= 0 or font.size > 72:
                    result.add_warning(f"fonts.{font_name}.size", f"Font size {font.size} may be inappropriate")
        
        # Layout validation
        if template.layout.spacing < 0 or template.layout.spacing > 50:
            result.add_warning("layout.spacing", f"Spacing {template.layout.spacing} may be inappropriate")
        
        return result
    
    def _is_valid_hex_color(self, color: str) -> bool:
        """Validate hex color format"""
        if not color or not color.startswith('#'):
            return False
        
        hex_part = color[1:]
        if len(hex_part) not in [3, 6]:
            return False
        
        try:
            int(hex_part, 16)
            return True
        except ValueError:
            return False
    
    def save_template(self, template: TemplateConfig, overwrite: bool = False) -> bool:
        """Save template to configuration"""
        try:
            # Validate template first
            validation = self.validate_template(template)
            if not validation.is_valid:
                self.logger.error(f"Cannot save invalid template: {validation.errors}")
                return False
            
            # Check if exists
            if template.id in self._templates and not overwrite:
                self.logger.warning(f"Template {template.id} already exists, use overwrite=True")
                return False
            
            # Add to cache
            self._templates[template.id] = template
            
            # Save to file
            return self._save_templates_to_file()
            
        except Exception as e:
            self.logger.error(f"Error saving template: {e}")
            return False
    
    def _save_templates_to_file(self) -> bool:
        """Save all templates to configuration file"""
        try:
            # Ensure config directory exists
            self.config_path.mkdir(exist_ok=True)
            
            # Convert templates to dict
            templates_dict = {}
            for template_id, template in self._templates.items():
                templates_dict[template_id] = self._template_to_dict(template)
            
            # Save to templates.json
            with open(self.templates_file, 'w', encoding='utf-8') as f:
                json.dump(templates_dict, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Saved {len(self._templates)} templates to {self.templates_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error saving templates to file: {e}")
            return False
    
    def _template_to_dict(self, template: TemplateConfig) -> Dict:
        """Convert template to dictionary for JSON serialization"""
        try:
            # Start with basic info
            template_dict = {
                "id": template.id,
                "name": template.name,
                "description": template.description
            }
            
            # Colors
            template_dict["colors"] = asdict(template.colors)
            
            # Fonts
            template_dict["fonts"] = {}
            for font_name, font_config in template.fonts.items():
                template_dict["fonts"][font_name] = asdict(font_config)
            
            # Layout
            template_dict["layout"] = {
                "margins": asdict(template.layout.margins),
                "spacing": template.layout.spacing,
                "bullet_style": template.layout.bullet_style.value,
                "header_alignment": template.layout.header_alignment.value,
                "image_alignment": template.layout.image_alignment.value
            }
            
            # Slide title
            template_dict["slide_title"] = asdict(template.slide_title)
            
            # Slide layouts
            template_dict["slide_layouts"] = {}
            for layout_name, layout_config in template.slide_layouts.items():
                layout_dict = asdict(layout_config)
                # Convert enums to strings
                if 'title_position' in layout_dict:
                    layout_dict['title_position'] = layout_config.title_position.value
                if 'subtitle_position' in layout_dict:
                    layout_dict['subtitle_position'] = layout_config.subtitle_position.value
                if 'content_alignment' in layout_dict:
                    layout_dict['content_alignment'] = layout_config.content_alignment.value
                template_dict["slide_layouts"][layout_name] = layout_dict
            
            return template_dict
            
        except Exception as e:
            self.logger.error(f"Error converting template to dict: {e}")
            return {}
    
    def reload_templates(self):
        """Reload templates from configuration files"""
        self._templates.clear()
        self._loaded = False
        self._load_templates()
    
    def get_template_preview_info(self, template_id: str) -> Dict[str, Any]:
        """Get template information for preview purposes"""
        template = self.get_template(template_id)
        if not template:
            return {}
        
        return {
            "id": template.id,
            "name": template.name,
            "description": template.description,
            "primary_color": template.colors.primary,
            "background_color": template.colors.background,
            "title_font": f"{template.fonts['title'].family} {template.fonts['title'].size}pt",
            "body_font": f"{template.fonts['body'].family} {template.fonts['body'].size}pt",
            "bullet_style": template.layout.bullet_style.value
        }
    
    def create_custom_template(
        self, 
        template_id: str, 
        base_template_id: str = "medico",
        modifications: Dict[str, Any] = None
    ) -> Optional[TemplateConfig]:
        """Create a custom template based on existing template"""
        try:
            # Get base template
            base_template = self.get_template(base_template_id)
            if not base_template:
                self.logger.error(f"Base template not found: {base_template_id}")
                return None
            
            # Create copy
            import copy
            custom_template = copy.deepcopy(base_template)
            custom_template.id = template_id
            custom_template.name = f"Custom - {template_id.title()}"
            
            # Apply modifications
            if modifications:
                self._apply_template_modifications(custom_template, modifications)
            
            return custom_template
            
        except Exception as e:
            self.logger.error(f"Error creating custom template: {e}")
            return None
    
    def _apply_template_modifications(self, template: TemplateConfig, modifications: Dict[str, Any]):
        """Apply modifications to template"""
        # This would implement specific modification logic
        # For now, basic implementation
        if "colors" in modifications:
            for color_name, color_value in modifications["colors"].items():
                if hasattr(template.colors, color_name):
                    setattr(template.colors, color_name, color_value)
        
        if "fonts" in modifications:
            for font_name, font_modifications in modifications["fonts"].items():
                if font_name in template.fonts:
                    for attr, value in font_modifications.items():
                        if hasattr(template.fonts[font_name], attr):
                            setattr(template.fonts[font_name], attr, value)
    
    def is_loaded(self) -> bool:
        """Check if templates are loaded"""
        return self._loaded
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get template manager statistics"""
        return {
            "templates_loaded": len(self._templates),
            "templates_available": list(self._templates.keys()),
            "config_path": str(self.config_path),
            "templates_file_exists": self.templates_file.exists(),
            "settings_file_exists": self.settings_file.exists()
        }