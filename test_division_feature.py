#!/usr/bin/env python3
"""
Test Division Feature for F4
Tests the intelligent division of large presentations
"""

import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from parser.main_parser import parse_markdown_content
from templates.template_orchestrator import TemplateOrchestrator
from pptx_generator import generate_presentation

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_large_content():
    """Create a large markdown content to test division"""
    
    base_content = """
# Seção {section_num}: Tópico Médico {section_num}

## Introdução da Seção {section_num}
Esta é uma seção sobre um tópico médico importante.

### Conceitos Fundamentais
- Conceito médico importante A
- Conceito médico importante B  
- Conceito médico importante C
- Conceito médico importante D

### Fisiopatologia
O mecanismo patológico envolve:
- Alteração celular tipo A
- Modificação molecular tipo B
- Cascata inflamatória específica
- Resposta imunológica adaptativa

### Diagnóstico
- Anamnese detalhada do paciente
- Exame físico sistemático
- Exames laboratoriais específicos
- Métodos de imagem diagnóstica

### Tratamento
- Abordagem medicamentosa inicial
- Terapias complementares disponíveis
- Procedimentos cirúrgicos quando indicados
- Acompanhamento e monitoramento

### Complicações
- Complicação aguda tipo A
- Complicação crônica tipo B
- Sequelas possíveis
- Prevenção de complicações

### Prognóstico
- Fatores prognósticos favoráveis
- Indicadores de mau prognóstico
- Sobrevida esperada
- Qualidade de vida pós-tratamento

## Conclusão da Seção {section_num}
Resumo dos pontos principais desta seção médica.
"""

    # Create 8 sections to generate a large presentation
    large_content = ""
    for i in range(1, 9):
        large_content += base_content.format(section_num=i) + "\n"
    
    # Add references at the end
    large_content += """
## Referências

1. Smith J, et al. Medical Topic Research Study. Medical Journal. 2023;45(2):123-134.
2. Johnson A, et al. Clinical Guidelines for Medical Practice. Clinical Review. 2023;12(3):45-56.
3. Williams B, et al. Treatment Outcomes Analysis. Medical Research. 2023;78(4):67-89.
4. Brown C, et al. Diagnostic Accuracy Study. Diagnostic Journal. 2023;23(1):12-23.
5. Davis D, et al. Therapeutic Interventions Review. Therapy Today. 2023;34(5):78-90.
"""
    
    return large_content

def test_division_feature():
    """Test the division feature with large presentations"""
    
    try:
        logger.info("🧪 Testing Division Feature for Large Presentations")
        logger.info("=" * 60)
        
        # Create large content
        large_content = create_large_content()
        logger.info(f"📄 Created large test content ({len(large_content)} characters)")
        
        # Step 1: Parse with F2
        logger.info("📄 Step 1: Parsing large content with F2")
        
        parser_output = parse_markdown_content(
            content=large_content,
            template_type="Público Médico",
            enable_llm=False,
            gemini_api_key="",
            progress_callback=lambda p, m: logger.info(f"  Parser: {p:.1%} - {m}")
        )
        
        if not parser_output.success:
            raise Exception(f"F2 parsing failed: {parser_output.error_message}")
        
        logger.info(f"✅ F2 Parser: {len(parser_output.slides)} slides generated")
        
        # Step 2: Apply templates with F3
        logger.info("🎨 Step 2: Applying templates with F3")
        
        orchestrator = TemplateOrchestrator()
        template_application = orchestrator.process_presentation(
            parser_output=parser_output,
            template_type="medico"
        )
        
        if not template_application.formatted_slides:
            raise Exception("F3 template application failed")
        
        logger.info(f"✅ F3 Template: {len(template_application.formatted_slides)} formatted slides")
        
        # Step 3: Generate PPTX with small division limit to force division
        logger.info("📊 Step 3: Generating PPTX with forced division")
        
        output_path = Path(__file__).parent / "test_output" / "division_test"
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Use small limit to force division
        max_slides_per_file = 15
        
        def progress_callback(progress):
            percentage = progress.get_percentage()
            phase = progress.current_phase
            current = progress.current_slide
            total = progress.total_slides
            file_num = progress.current_file
            total_files = progress.total_files
            
            if total_files > 1:
                file_info = f" | File {file_num}/{total_files}"
            else:
                file_info = ""
            
            if current > 0:
                logger.info(f"  F4: {percentage:.1f}% - {phase} ({current}/{total}){file_info}")
            else:
                logger.info(f"  F4: {percentage:.1f}% - {phase}{file_info}")
        
        # Generate PPTX with division
        pptx_result = generate_presentation(
            template_application=template_application,
            output_path=output_path,
            auto_open=False,
            max_slides_per_file=max_slides_per_file,
            progress_callback=progress_callback
        )
        
        if not pptx_result.success:
            error_msg = "F4 PPTX generation failed"
            if pptx_result.errors:
                error_msg += f": {pptx_result.errors[0].error_message}"
            raise Exception(error_msg)
        
        # Analyze results
        files_count = len(pptx_result.files)
        total_slides = pptx_result.total_slides
        division_applied = pptx_result.division_applied
        
        logger.info("=" * 60)
        logger.info("📊 DIVISION TEST RESULTS:")
        logger.info(f"  • Total slides: {total_slides}")
        logger.info(f"  • Max slides per file: {max_slides_per_file}")
        logger.info(f"  • Files generated: {files_count}")
        logger.info(f"  • Division applied: {division_applied}")
        logger.info(f"  • Processing time: {pptx_result.processing_time:.2f}s")
        
        # List generated files with details
        logger.info("\n📁 Generated Files:")
        for i, file_info in enumerate(pptx_result.files, 1):
            size_mb = file_info.file_size / (1024 * 1024)
            logger.info(f"  {i}. {file_info.filename}")
            logger.info(f"     - Slides: {file_info.slide_count}")
            logger.info(f"     - Size: {size_mb:.1f}MB")
            logger.info(f"     - Range: {file_info.slide_range[0]}-{file_info.slide_range[1]}")
        
        # Validate division worked correctly
        if total_slides > max_slides_per_file:
            if not division_applied:
                raise Exception("Division should have been applied but wasn't")
            if files_count <= 1:
                raise Exception("Multiple files should have been generated")
            logger.info("✅ Division feature working correctly!")
        else:
            logger.info("✅ No division needed - presentation size was acceptable")
        
        logger.info("=" * 60)
        logger.info("🎉 DIVISION FEATURE TEST SUCCESSFUL!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Division feature test failed: {e}", exc_info=True)
        return False

def main():
    """Main test function"""
    
    print("🧪 Division Feature Test")
    print("Testing automatic division of large presentations")
    print("=" * 50)
    
    success = test_division_feature()
    
    print("=" * 50)
    if success:
        print("✅ DIVISION TEST PASSED! Feature working correctly.")
    else:
        print("❌ DIVISION TEST FAILED! Check the logs for details.")
        sys.exit(1)

if __name__ == "__main__":
    main()