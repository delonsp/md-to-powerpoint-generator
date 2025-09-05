#!/usr/bin/env python3
"""
Test script for F3 Templates integration
Validates the complete pipeline: F2 Parser → F3 Templates
"""

import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from parser.main_parser import parse_markdown_content
from templates.template_orchestrator import TemplateOrchestrator

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_template_integration():
    """Test the complete F2 → F3 integration"""
    
    # Sample medical markdown content
    test_content = """
# Hiperplasia Benigna da Próstata

## Introdução
A hiperplasia benigna da próstata (HBP) é uma condição comum em homens acima dos 50 anos.

## Fisiopatologia
- Crescimento nodular da zona de transição prostática
- Aumento da resistência uretral
- Sintomas do trato urinário inferior (STUI)

## Diagnóstico
### Anamnese
- Avaliação dos sintomas pelo IPSS
- História urológica detalhada

### Exame Físico
- Toque retal
- Avaliação do abdome inferior

## Tratamento
### Medicamentoso
- Alfa-bloqueadores (tamsulosina, doxazosina)
- Inibidores da 5-alfa redutase (finasterida, dutasterida)

### Cirúrgico
- Ressecção transuretral da próstata (RTU-P)
- Enucleação prostática a laser

## Referências
1. McVary KT, Roehrborn CG, Avins AL. American Urological Association Guideline: Management of Benign Prostatic Hyperplasia. 2019.
2. EAU Guidelines on Management of Non-neurogenic Male Lower Urinary Tract Symptoms. 2020.
"""

    try:
        logger.info("Starting F3 integration test...")
        
        # Step 1: Test F2 parsing
        logger.info("Testing F2 parser...")
        parser_output = parse_markdown_content(
            content=test_content,
            template_type="Público Médico",
            enable_llm=False,  # Disable LLM for testing
            gemini_api_key="",
            progress_callback=lambda p, m: logger.info(f"Progress: {p:.1%} - {m}")
        )
        
        if not parser_output.success:
            raise Exception(f"F2 parsing failed: {parser_output.error_message}")
        
        logger.info(f"F2 parsing successful: {len(parser_output.slides)} slides")
        
        # Step 2: Test F3 template orchestrator
        logger.info("Testing F3 template orchestrator...")
        orchestrator = TemplateOrchestrator()
        
        # Test both template types
        for template_type in ["medico", "leigo"]:
            logger.info(f"Testing template type: {template_type}")
            
            template_application = orchestrator.process_presentation(
                parser_output=parser_output,
                template_type=template_type
            )
            
            if not template_application.formatted_slides:
                raise Exception(f"Template application failed for {template_type}")
            
            logger.info(f"Template {template_type} applied successfully:")
            logger.info(f"  - {len(template_application.formatted_slides)} formatted slides")
            logger.info(f"  - Template: {template_application.template_used.name}")
            logger.info(f"  - Warnings: {len(template_application.warnings)}")
            
            if template_application.warnings:
                for warning in template_application.warnings:
                    logger.warning(f"  - {warning}")
        
        # Step 3: Test template preview
        logger.info("Testing template preview...")
        preview = orchestrator.preview_template_application(parser_output, "medico")
        
        if "error" in preview:
            logger.error(f"Preview failed: {preview['error']}")
        else:
            logger.info("Preview successful:")
            logger.info(f"  - Template: {preview['template_info']['name']}")
            logger.info(f"  - Total slides: {preview['slide_preview']['total_slides']}")
            logger.info(f"  - Content slides: {preview['slide_preview']['content_slides']}")
        
        # Step 4: Test template listing
        logger.info("Testing available templates...")
        available_templates = orchestrator.get_available_templates()
        logger.info(f"Found {len(available_templates)} templates:")
        for template in available_templates:
            logger.info(f"  - {template['name']} ({template['audience']})")
        
        # Step 5: Test validation
        logger.info("Testing parser output validation...")
        validation_issues = orchestrator.validate_parser_output(parser_output)
        if validation_issues:
            logger.warning("Validation issues found:")
            for issue in validation_issues:
                logger.warning(f"  - {issue}")
        else:
            logger.info("No validation issues found")
        
        logger.info("F3 integration test completed successfully! ✅")
        return True
        
    except Exception as e:
        logger.error(f"F3 integration test failed: {e}", exc_info=True)
        return False

def main():
    """Main test function"""
    print("🧪 Starting F3 Template Integration Test")
    print("=" * 50)
    
    success = test_template_integration()
    
    print("=" * 50)
    if success:
        print("✅ All tests passed! F3 integration is working correctly.")
    else:
        print("❌ Tests failed! Check the logs for details.")
        sys.exit(1)

if __name__ == "__main__":
    main()