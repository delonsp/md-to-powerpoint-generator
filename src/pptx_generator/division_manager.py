"""
Division Manager for F4 - Geração PPTX  
Handles intelligent division of large presentations
"""

import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

# Import F3 models
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))
from templates.models import FormattedSlide

# Import F4 models
from .models import PPTXGenerationConfig, DivisionPoint, DivisionStrategy

logger = logging.getLogger(__name__)

@dataclass
class SlideGroup:
    """A group of slides for a single file"""
    slides: List[FormattedSlide]
    start_index: int
    end_index: int
    has_title: bool = False
    has_references: bool = False
    estimated_size: int = 0

class DivisionManager:
    """Manages intelligent division of large presentations"""
    
    def __init__(self, config: PPTXGenerationConfig):
        self.config = config
        self.logger = logging.getLogger(__name__ + ".DivisionManager")
    
    def divide_slides(self, slides: List[FormattedSlide]) -> List[List[FormattedSlide]]:
        """
        Divide slides into groups based on the configured strategy
        
        Args:
            slides: List of formatted slides to divide
            
        Returns:
            List of slide groups (each group becomes one file)
        """
        
        total_slides = len(slides)
        max_per_file = self.config.settings.max_slides_per_file
        
        self.logger.info(f"Dividing {total_slides} slides (max {max_per_file} per file)")
        
        if total_slides <= max_per_file:
            return [slides]  # No division needed
        
        if self.config.division_strategy == DivisionStrategy.INTELLIGENT:
            return self._intelligent_division(slides)
        elif self.config.division_strategy == DivisionStrategy.SECTION_BASED:
            return self._section_based_division(slides)
        else:
            return self._simple_division(slides)
    
    def _intelligent_division(self, slides: List[FormattedSlide]) -> List[List[FormattedSlide]]:
        """Intelligent division combining multiple strategies"""
        
        try:
            # First, try section-based division
            section_groups = self._find_section_division_points(slides)
            
            if section_groups:
                # Check if section-based division creates reasonable groups
                valid_groups = self._validate_and_adjust_groups(section_groups)
                if valid_groups:
                    return self._finalize_groups(slides, valid_groups)
            
            # Fallback to content-aware division
            content_groups = self._content_aware_division(slides)
            return self._finalize_groups(slides, content_groups)
            
        except Exception as e:
            self.logger.error(f"Error in intelligent division: {e}")
            return self._simple_division(slides)
    
    def _section_based_division(self, slides: List[FormattedSlide]) -> List[List[FormattedSlide]]:
        """Division based on slide sections and types"""
        
        division_points = self._find_section_division_points(slides)
        return self._finalize_groups(slides, division_points)
    
    def _simple_division(self, slides: List[FormattedSlide]) -> List[List[FormattedSlide]]:
        """Simple division by slide count"""
        
        max_per_file = self.config.settings.max_slides_per_file
        groups = []
        
        for i in range(0, len(slides), max_per_file):
            end_index = min(i + max_per_file, len(slides))
            groups.append(slides[i:end_index])
        
        self.logger.info(f"Simple division created {len(groups)} groups")
        return groups
    
    def _find_section_division_points(self, slides: List[FormattedSlide]) -> List[int]:
        """Find good division points based on slide content and types"""
        
        division_points = []
        current_count = 0
        max_per_file = self.config.settings.max_slides_per_file
        
        # Identify potential division points
        potential_points = []
        
        for i, slide in enumerate(slides):
            current_count += 1
            
            # Check for section breaks
            section_score = self._evaluate_section_break(slide, i, slides)
            
            if section_score > 0:
                potential_points.append({
                    'index': i,
                    'score': section_score,
                    'reason': self._get_break_reason(slide, i, slides)
                })
            
            # If we're approaching the limit, look for the best division point
            if current_count >= max_per_file - 10:  # Within 10 slides of limit
                best_point = self._find_best_division_point(
                    potential_points, 
                    i, 
                    current_count, 
                    max_per_file
                )
                
                if best_point is not None:
                    division_points.append(best_point)
                    current_count = 0
                    potential_points = []
        
        return division_points
    
    def _evaluate_section_break(self, slide: FormattedSlide, index: int, all_slides: List[FormattedSlide]) -> float:
        """Evaluate how good this position is for a section break (0-1 score)"""
        
        score = 0.0
        
        # High score for end of major sections
        if slide.slide_type == "referencias":
            score += 0.9  # References are natural ending points
        
        # Check slide title for section indicators
        if slide.title:
            title_lower = slide.title.text.lower()
            
            # Section ending indicators
            if any(word in title_lower for word in ['conclusão', 'conclusões', 'summary', 'resumo']):
                score += 0.8
            
            # New section starting indicators (next slide)
            if index < len(all_slides) - 1:
                next_slide = all_slides[index + 1]
                if next_slide.title:
                    next_title = next_slide.title.text.lower()
                    if any(word in next_title for word in ['introdução', 'desenvolvimento', 'métodos', 'resultados']):
                        score += 0.7
        
        # Content-based scoring
        if slide.content:
            # Slides with fewer content items are better break points
            if len(slide.content) <= 2:
                score += 0.3
        
        # Avoid breaking on image-heavy slides
        image_count = sum(1 for element in slide.content if element.element_type == "image")
        if image_count > 0:
            score -= 0.2
        
        return min(score, 1.0)
    
    def _get_break_reason(self, slide: FormattedSlide, index: int, all_slides: List[FormattedSlide]) -> str:
        """Get human-readable reason for the break"""
        
        if slide.slide_type == "referencias":
            return "end_of_references"
        
        if slide.title:
            title_lower = slide.title.text.lower()
            if 'conclusão' in title_lower or 'conclusion' in title_lower:
                return "end_of_conclusion"
            if 'resumo' in title_lower or 'summary' in title_lower:
                return "end_of_summary"
        
        return "content_break"
    
    def _find_best_division_point(
        self, 
        potential_points: List[Dict], 
        current_index: int, 
        current_count: int,
        max_per_file: int
    ) -> Optional[int]:
        """Find the best division point from potential candidates"""
        
        if not potential_points:
            # No good candidates, use current position
            return current_index
        
        # Sort by score (higher is better)
        potential_points.sort(key=lambda x: x['score'], reverse=True)
        
        # Prefer points that don't exceed the limit too much
        best_point = None
        best_score = -1
        
        for point in potential_points:
            point_index = point['index']
            
            # Calculate how close to ideal this point is
            distance_penalty = abs(point_index - (current_count - max_per_file)) / max_per_file
            adjusted_score = point['score'] - distance_penalty
            
            if adjusted_score > best_score:
                best_score = adjusted_score
                best_point = point_index
        
        return best_point
    
    def _content_aware_division(self, slides: List[FormattedSlide]) -> List[int]:
        """Division that considers content relationships"""
        
        division_points = []
        current_count = 0
        max_per_file = self.config.settings.max_slides_per_file
        
        i = 0
        while i < len(slides):
            current_count += 1
            
            if current_count >= max_per_file:
                # Find a good stopping point within next 10 slides
                best_stop = self._find_content_break_point(slides, i, min(i + 10, len(slides)))
                division_points.append(best_stop)
                current_count = 0
                i = best_stop
            else:
                i += 1
        
        return division_points
    
    def _find_content_break_point(self, slides: List[FormattedSlide], start: int, end: int) -> int:
        """Find the best content break point in a range"""
        
        best_index = start
        best_score = 0
        
        for i in range(start, end):
            if i >= len(slides):
                break
            
            score = self._evaluate_section_break(slides[i], i, slides)
            if score > best_score:
                best_score = score
                best_index = i
        
        return best_index
    
    def _validate_and_adjust_groups(self, division_points: List[int]) -> Optional[List[int]]:
        """Validate division points and adjust if necessary"""
        
        if not division_points:
            return None
        
        max_per_file = self.config.settings.max_slides_per_file
        min_per_file = max(10, max_per_file // 4)  # At least 25% of max or 10 slides
        
        validated_points = []
        last_point = 0
        
        for point in division_points:
            group_size = point - last_point
            
            if group_size < min_per_file:
                # Group too small, skip this division point
                continue
            elif group_size > max_per_file * 1.5:
                # Group too large, add intermediate point
                intermediate = last_point + max_per_file
                validated_points.append(intermediate)
                last_point = intermediate
                
                # Check if we need another intermediate point
                remaining = point - intermediate
                if remaining > max_per_file:
                    continue  # Will be handled in next iteration
            
            validated_points.append(point)
            last_point = point
        
        return validated_points if validated_points else None
    
    def _finalize_groups(self, slides: List[FormattedSlide], division_points: List[int]) -> List[List[FormattedSlide]]:
        """Convert division points to actual slide groups"""
        
        if not division_points:
            return [slides]
        
        groups = []
        last_index = 0
        
        for point in division_points:
            if point > last_index:
                groups.append(slides[last_index:point])
                last_index = point
        
        # Add remaining slides
        if last_index < len(slides):
            groups.append(slides[last_index:])
        
        # Move references to last group
        groups = self._move_references_to_last_group(groups)
        
        self.logger.info(f"Created {len(groups)} slide groups with sizes: {[len(g) for g in groups]}")
        return groups
    
    def _move_references_to_last_group(self, groups: List[List[FormattedSlide]]) -> List[List[FormattedSlide]]:
        """Move all reference slides to the last group"""
        
        if len(groups) <= 1:
            return groups
        
        reference_slides = []
        
        # Extract reference slides from all groups except the last
        for i in range(len(groups) - 1):
            group = groups[i]
            non_ref_slides = []
            
            for slide in group:
                if slide.slide_type == "referencias":
                    reference_slides.append(slide)
                else:
                    non_ref_slides.append(slide)
            
            groups[i] = non_ref_slides
        
        # Add reference slides to the last group
        if reference_slides:
            groups[-1].extend(reference_slides)
            self.logger.info(f"Moved {len(reference_slides)} reference slides to last group")
        
        return groups
    
    def get_division_summary(self, groups: List[List[FormattedSlide]]) -> Dict[str, Any]:
        """Get summary information about the division"""
        
        return {
            "total_groups": len(groups),
            "group_sizes": [len(group) for group in groups],
            "total_slides": sum(len(group) for group in groups),
            "has_references": any(
                any(slide.slide_type == "referencias" for slide in group)
                for group in groups
            ),
            "largest_group": max(len(group) for group in groups) if groups else 0,
            "smallest_group": min(len(group) for group in groups) if groups else 0
        }