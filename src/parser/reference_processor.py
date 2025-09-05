"""
Reference processor for F2 - Parser Markdown Básico
Handles extraction and formatting of bibliographic references to Vancouver style
"""

import re
import logging
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
import requests
from urllib.parse import quote

from .models import Reference

logger = logging.getLogger(__name__)

@dataclass
class ReferencePattern:
    """Pattern for matching different reference formats"""
    name: str
    pattern: str
    groups: Dict[str, int]  # Mapping of field names to regex group numbers

class ReferenceProcessor:
    """Processes and formats bibliographic references"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__ + ".ReferenceProcessor")
        self._setup_patterns()
    
    def _setup_patterns(self):
        """Setup regex patterns for different reference formats"""
        self.patterns = [
            # Standard journal format: Author et al. Title. Journal. Year;Volume:Pages.
            ReferencePattern(
                name="journal_standard",
                pattern=r'^(.+?)\.\s*(.+?)\.\s*(.+?)\.\s*(\d{4});?(\d+)(?:\((\d+)\))?:(\d+)-?(\d+)?\.?\s*(?:PMID:?\s*(\d+))?',
                groups={
                    "authors": 1, "title": 2, "journal": 3, "year": 4,
                    "volume": 5, "issue": 6, "start_page": 7, "end_page": 8, "pmid": 9
                }
            ),
            # Simplified journal: Author. Title. Journal Year.
            ReferencePattern(
                name="journal_simple", 
                pattern=r'^(.+?)\.\s*(.+?)\.\s*(.+?)\s+(\d{4})\.?\s*(?:PMID:?\s*(\d+))?',
                groups={"authors": 1, "title": 2, "journal": 3, "year": 4, "pmid": 5}
            ),
            # Book format: Author. Title. Publisher; Year.
            ReferencePattern(
                name="book",
                pattern=r'^(.+?)\.\s*(.+?)\.\s*(.+?);\s*(\d{4})\.?',
                groups={"authors": 1, "title": 2, "publisher": 3, "year": 4}
            ),
            # Conference/Chapter: Author. Title. In: Editor, editor. Book Title. Publisher; Year:pages.
            ReferencePattern(
                name="chapter",
                pattern=r'^(.+?)\.\s*(.+?)\.\s*In:\s*(.+?),?\s*editors?\.\s*(.+?)\.\s*(.+?);\s*(\d{4}):(\d+)-(\d+)\.?',
                groups={
                    "authors": 1, "title": 2, "editors": 3, "book_title": 4,
                    "publisher": 5, "year": 6, "start_page": 7, "end_page": 8
                }
            ),
            # Web/URL format: Author. Title. Website. Year. Available from: URL
            ReferencePattern(
                name="web",
                pattern=r'^(.+?)\.\s*(.+?)\.\s*(.+?)\.\s*(\d{4})\.?\s*Available\s+from:\s*(https?://\S+)',
                groups={"authors": 1, "title": 2, "website": 3, "year": 4, "url": 5}
            ),
            # PMID only: anything with PMID
            ReferencePattern(
                name="pmid_only",
                pattern=r'.*PMID:?\s*(\d+).*',
                groups={"pmid": 1}
            )
        ]
    
    def extract_references(self, content: str) -> List[Reference]:
        """
        Extract references from markdown content
        
        Args:
            content: Full markdown content
            
        Returns:
            List of Reference objects
        """
        references = []
        lines = content.split('\n')
        
        # Find references section
        in_references = False
        reference_lines = []
        
        for line in lines:
            line = line.strip()
            
            # Check for references section start
            if re.match(r'^#+\s*refer[eê]ncia', line, re.IGNORECASE):
                in_references = True
                continue
            
            # Check for next section (end of references)
            if in_references and re.match(r'^#+', line):
                break
            
            # Collect reference lines
            if in_references and line:
                reference_lines.append(line)
        
        # Process collected reference lines
        if reference_lines:
            references = self._parse_reference_lines(reference_lines)
        
        self.logger.info(f"Extracted {len(references)} references")
        return references
    
    def _parse_reference_lines(self, lines: List[str]) -> List[Reference]:
        """Parse individual reference lines"""
        references = []
        current_ref = ""
        
        for line in lines:
            # Check if line starts a new reference (numbered)
            if re.match(r'^\s*\d+\.', line) or re.match(r'^\s*\[\d+\]', line):
                # Process previous reference if exists
                if current_ref.strip():
                    ref = self._parse_single_reference(current_ref.strip())
                    if ref:
                        references.append(ref)
                
                # Start new reference
                current_ref = line
            else:
                # Continue previous reference
                current_ref += " " + line
        
        # Process last reference
        if current_ref.strip():
            ref = self._parse_single_reference(current_ref.strip())
            if ref:
                references.append(ref)
        
        return references
    
    def _parse_single_reference(self, ref_text: str) -> Optional[Reference]:
        """Parse a single reference string"""
        
        # Clean up numbering
        ref_text = re.sub(r'^\s*\d+\.\s*', '', ref_text)
        ref_text = re.sub(r'^\s*\[\d+\]\s*', '', ref_text)
        
        if len(ref_text.strip()) < 10:  # Too short to be a valid reference
            return None
        
        # Try each pattern
        for pattern_info in self.patterns:
            match = re.match(pattern_info.pattern, ref_text, re.IGNORECASE)
            if match:
                ref = self._create_reference_from_match(ref_text, match, pattern_info)
                if ref:
                    self.logger.debug(f"Parsed reference using pattern '{pattern_info.name}'")
                    return ref
        
        # No pattern matched - create basic reference
        self.logger.debug(f"No pattern matched, creating basic reference")
        return Reference(
            id="",
            original_text=ref_text,
            vancouver_format=ref_text,  # Use original as-is
            ref_type="other"
        )
    
    def _create_reference_from_match(self, original_text: str, match: re.Match, pattern: ReferencePattern) -> Optional[Reference]:
        """Create Reference object from regex match"""
        
        try:
            # Extract matched groups
            groups = {}
            for field, group_num in pattern.groups.items():
                if group_num <= len(match.groups()) and match.group(group_num):
                    groups[field] = match.group(group_num).strip()
            
            # Create reference
            ref = Reference(
                id="",
                original_text=original_text,
                pmid=groups.get("pmid"),
                ref_type=self._determine_reference_type(pattern.name, groups)
            )
            
            # Format to Vancouver style
            ref.vancouver_format = self._format_to_vancouver(groups, pattern.name)
            
            return ref
            
        except Exception as e:
            self.logger.warning(f"Error creating reference from match: {e}")
            return None
    
    def _determine_reference_type(self, pattern_name: str, groups: Dict[str, str]) -> str:
        """Determine reference type from pattern and content"""
        if "journal" in pattern_name:
            return "journal"
        elif "book" in pattern_name:
            return "book"
        elif "chapter" in pattern_name:
            return "conference"
        elif "web" in pattern_name:
            return "other"
        else:
            return "journal"  # Default assumption
    
    def _format_to_vancouver(self, groups: Dict[str, str], pattern_name: str) -> str:
        """Format reference to Vancouver style"""
        
        try:
            if pattern_name == "journal_standard" or pattern_name == "journal_simple":
                # Vancouver journal format: Authors. Title. Journal. Year;Volume(Issue):Pages.
                authors = self._format_authors_vancouver(groups.get("authors", ""))
                title = groups.get("title", "").rstrip('.')
                journal = self._format_journal_name(groups.get("journal", ""))
                year = groups.get("year", "")
                
                # Basic format
                vancouver = f"{authors}. {title}. {journal}. {year}"
                
                # Add volume/issue/pages if available
                volume = groups.get("volume")
                issue = groups.get("issue")
                start_page = groups.get("start_page")
                end_page = groups.get("end_page")
                
                if volume:
                    vancouver += f";{volume}"
                    if issue:
                        vancouver += f"({issue})"
                    if start_page:
                        vancouver += f":{start_page}"
                        if end_page:
                            vancouver += f"-{end_page}"
                
                vancouver += "."
                
            elif pattern_name == "book":
                # Vancouver book format: Authors. Title. Publisher; Year.
                authors = self._format_authors_vancouver(groups.get("authors", ""))
                title = groups.get("title", "").rstrip('.')
                publisher = groups.get("publisher", "")
                year = groups.get("year", "")
                
                vancouver = f"{authors}. {title}. {publisher}; {year}."
                
            elif pattern_name == "chapter":
                # Vancouver chapter format: Authors. Title. In: Editors, editors. Book Title. Publisher; Year. p. pages.
                authors = self._format_authors_vancouver(groups.get("authors", ""))
                title = groups.get("title", "").rstrip('.')
                editors = groups.get("editors", "")
                book_title = groups.get("book_title", "").rstrip('.')
                publisher = groups.get("publisher", "")
                year = groups.get("year", "")
                start_page = groups.get("start_page", "")
                end_page = groups.get("end_page", "")
                
                vancouver = f"{authors}. {title}. In: {editors}, editors. {book_title}. {publisher}; {year}"
                if start_page:
                    if end_page:
                        vancouver += f". p. {start_page}-{end_page}"
                    else:
                        vancouver += f". p. {start_page}"
                vancouver += "."
                
            elif pattern_name == "web":
                # Vancouver web format: Authors. Title [Internet]. Website; Year [cited Date]. Available from: URL
                authors = self._format_authors_vancouver(groups.get("authors", ""))
                title = groups.get("title", "").rstrip('.')
                website = groups.get("website", "")
                year = groups.get("year", "")
                url = groups.get("url", "")
                
                from datetime import datetime
                today = datetime.now().strftime("%Y %b %d")
                
                vancouver = f"{authors}. {title} [Internet]. {website}; {year} [cited {today}]. Available from: {url}"
                
            else:
                # Fallback - return original
                vancouver = groups.get("original_text", "Unknown reference format")
            
            return vancouver
            
        except Exception as e:
            self.logger.warning(f"Error formatting Vancouver style: {e}")
            # Return original text as fallback
            return groups.get("original_text", "Formatting error")
    
    def _format_authors_vancouver(self, authors_text: str) -> str:
        """Format authors to Vancouver style"""
        if not authors_text:
            return "Anonymous"
        
        # Handle common patterns
        authors_text = authors_text.strip()
        
        # If already contains "et al", use as-is
        if "et al" in authors_text.lower():
            return authors_text
        
        # Split by common separators
        separators = [', ', ' and ', ' & ', ';']
        authors = [authors_text]
        
        for sep in separators:
            if sep in authors_text:
                authors = authors_text.split(sep)
                break
        
        # Format first few authors
        if len(authors) == 1:
            return authors[0].strip()
        elif len(authors) <= 6:
            # List all authors for 6 or fewer
            formatted = []
            for author in authors:
                formatted.append(author.strip())
            return ', '.join(formatted[:-1]) + ' and ' + formatted[-1] if len(formatted) > 1 else formatted[0]
        else:
            # Use first 6 authors + et al for more than 6
            formatted = []
            for author in authors[:6]:
                formatted.append(author.strip())
            return ', '.join(formatted) + ', et al'
    
    def _format_journal_name(self, journal: str) -> str:
        """Format journal name (could be expanded with abbreviations)"""
        # Basic cleanup
        journal = journal.strip()
        
        # Common abbreviations (could be expanded)
        abbreviations = {
            'New England Journal of Medicine': 'N Engl J Med',
            'Journal of the American Medical Association': 'JAMA',
            'The Lancet': 'Lancet',
            'Nature Medicine': 'Nat Med',
            'Clinical Chemistry': 'Clin Chem',
            'American Journal of Clinical Nutrition': 'Am J Clin Nutr'
        }
        
        return abbreviations.get(journal, journal)
    
    def generate_pmid_links(self, references: List[Reference]) -> List[Reference]:
        """Add PMID links to references that have PMID numbers"""
        
        for ref in references:
            if ref.pmid and not ref.pmid_link:
                ref.pmid_link = f"https://pubmed.ncbi.nlm.nih.gov/{ref.pmid}/"
                self.logger.debug(f"Added PMID link for reference: {ref.pmid}")
        
        return references
    
    def validate_references(self, references: List[Reference]) -> List[str]:
        """Validate references and return list of issues"""
        issues = []
        
        for i, ref in enumerate(references, 1):
            # Check minimum length
            if len(ref.original_text) < 20:
                issues.append(f"Reference {i}: Very short ({len(ref.original_text)} chars)")
            
            # Check for basic elements
            if not any(word in ref.original_text.lower() for word in ['journal', 'book', 'conference', 'http', 'doi']):
                issues.append(f"Reference {i}: No clear publication type identified")
            
            # Check year format
            year_pattern = r'\b(19|20)\d{2}\b'
            if not re.search(year_pattern, ref.original_text):
                issues.append(f"Reference {i}: No valid year found")
            
            # Check PMID format
            if ref.pmid and not re.match(r'^\d+$', ref.pmid):
                issues.append(f"Reference {i}: Invalid PMID format: {ref.pmid}")
        
        return issues
    
    def create_references_slide_content(self, references: List[Reference]) -> List[str]:
        """Create content for references slide"""
        if not references:
            return ["Nenhuma referência encontrada"]
        
        slide_content = []
        
        for i, ref in enumerate(references, 1):
            # Use Vancouver format if available, otherwise original
            ref_text = ref.vancouver_format if ref.vancouver_format else ref.original_text
            
            # Add PMID link if available
            if ref.pmid_link:
                ref_text += f" [PMID: {ref.pmid}]"
            
            # Format as numbered reference
            slide_content.append(f"{i}. {ref_text}")
        
        return slide_content