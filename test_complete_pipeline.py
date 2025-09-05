#!/usr/bin/env python3
"""
Complete Pipeline Test: F1 → F2 → F3 → F4
Tests the full markdown to PowerPoint generation workflow
"""

import sys
import logging
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from parser.main_parser import parse_markdown_content
from templates.template_orchestrator import TemplateOrchestrator
from pptx_generator import generate_presentation

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_complete_pipeline():
    """Test the complete F1→F2→F3→F4 pipeline"""
    
    # Sample medical markdown content (larger for testing division)
    test_content = """
# Hiperplasia Benigna da Próstata (HBP)

## Introdução
A hiperplasia benigna da próstata (HBP) é uma condição comum em homens acima dos 50 anos de idade, caracterizada pelo crescimento não-canceroso da glândula prostática.

### Epidemiologia
- Prevalência aumenta com a idade
- 50% dos homens aos 60 anos
- 90% dos homens aos 85 anos
- Principal causa de STUI em homens idosos

### Importância Clínica
- Impacto significativo na qualidade de vida
- Custos elevados para o sistema de saúde
- Progressão pode levar a complicações graves

## Desenvolvimento

### Fisiopatologia
A HBP resulta de um processo complexo que envolve múltiplos fatores:

#### Fatores Hormonais
- Dihidrotestosterona (DHT) é o andrógeno principal
- Conversão da testosterona pela 5α-redutase
- Papel dos estrógenos no envelhecimento

#### Crescimento Celular
- Hiperplasia das células epiteliais e estromais
- Desequilíbrio entre proliferação e apoptose
- Inflamação crônica como fator contributivo

#### Alterações Anatômicas
- Crescimento da zona de transição
- Compressão da uretra prostática
- Aumento da resistência ao fluxo urinário

### Apresentação Clínica

#### Sintomas do Trato Urinário Inferior (STUI)
Os sintomas são divididos em duas categorias principais:

##### Sintomas Obstrutivos
- Diminuição do jato urinário
- Hesitação para iniciar a micção
- Intermitência do jato
- Sensação de esvaziamento incompleto
- Gotejamento pós-miccional

##### Sintomas Irritativos
- Frequência urinária aumentada
- Urgência miccional
- Noctúria
- Incontinência de urgência

#### Complicações
- Retenção urinária aguda
- Infecções do trato urinário recorrentes
- Calculose vesical
- Insuficiência renal
- Hematúria

### Diagnóstico

#### Anamnese
Avaliação detalhada incluindo:
- História dos sintomas (IPSS)
- Medicamentos em uso
- Cirurgias prévias
- Comorbidades

#### Exame Físico
- Toque retal (volume, consistência)
- Exame do abdome inferior
- Avaliação neurológica básica

#### Exames Complementares

##### Exames Laboratoriais
- Creatinina sérica
- PSA total (se expectativa > 10 anos)
- Urina I com urocultura

##### Exames de Imagem
- Ultrassom de vias urinárias
- Resíduo pós-miccional
- Ultrassom transretal (casos selecionados)

##### Estudos Funcionais
- Urofluxometria
- Estudo urodinâmico (casos complexos)
- Cistoscopia (indicações específicas)

### Tratamento

#### Conduta Expectante
Indicada para pacientes com:
- IPSS < 7 (sintomas leves)
- Ausência de complicações
- Qualidade de vida preservada

#### Tratamento Medicamentoso

##### Alfa-bloqueadores
Mecanismo: Relaxamento do músculo liso prostático
- Tamsulosina 0,4mg/dia
- Doxazosina 2-8mg/dia
- Silodosina 8mg/dia

##### Inibidores da 5α-redutase
Mecanismo: Redução do volume prostático
- Finasterida 5mg/dia
- Dutasterida 0,5mg/dia
- Indicados para próstatas > 40g

##### Terapia Combinada
- Associação de alfa-bloqueador + inibidor 5α-redutase
- Indicada para próstatas grandes (> 40g)
- Estudos MTOPS e CombAT

##### Outros Medicamentos
- Inibidores da fosfodiesterase-5
- Antimuscarínicos (casos selecionados)
- Beta-3 agonistas

#### Tratamento Cirúrgico

##### Indicações Absolutas
- Retenção urinária recorrente
- Insuficiência renal por obstrução
- ITU recorrentes
- Calculose vesical secundária
- Hematúria macroscópica recorrente

##### Indicações Relativas
- IPSS > 7 com falha do tratamento clínico
- Qualidade de vida comprometida
- Preferência do paciente

##### Técnicas Cirúrgicas

###### Ressecção Transuretral (RTU-P)
- Padrão-ouro para próstatas 30-80g
- Morbidade e mortalidade baixas
- Resultados duradouros

###### Enucleação a Laser
- HoLEP (Holmium Laser Enucleation)
- Indicada para próstatas > 80g
- Menor sangramento
- Internação mais curta

###### Vaporização a Laser
- Fotovaporização com KTP/LBO
- GreenLight PVP
- Menor morbidade
- Pacientes anticoagulados

###### Cirurgia Aberta
- Prostatectomia suprapúbica
- Indicada para próstatas > 100g
- Comorbidades que contraindicam RTU

#### Terapias Minimamente Invasivas
- Termoterapia transuretral (TUMT)
- Ablação transuretral (TUNA)
- Stents prostáticos
- Embolização arterial prostática
- Sistema UroLift

## Conclusões

### Pontos Principais
A hiperplasia benigna da próstata é uma condição prevalente que requer abordagem individualizada:

1. **Diagnóstico precoce** através de anamnese detalhada e exame físico
2. **Estratificação adequada** do risco e gravidade dos sintomas
3. **Tratamento escalonado** desde observação até cirurgia
4. **Acompanhamento regular** para ajuste terapêutico

### Perspectivas Futuras
- Desenvolvimento de novos medicamentos
- Técnicas cirúrgicas menos invasivas
- Medicina personalizada baseada em biomarcadores
- Telemedicina para acompanhamento

### Recomendações Práticas
- Educação do paciente sobre a condição
- Modificações do estilo de vida
- Adesão ao tratamento medicamentoso
- Seguimento regular conforme guidelines

## Referências

1. Gravas S, Cornu JN, Gacci M, et al. EAU Guidelines on Management of Non-neurogenic Male Lower Urinary Tract Symptoms (LUTS), incl. Benign Prostatic Obstruction (BPO). European Association of Urology; 2023.

2. Foster HE, Barry MJ, Dahm P, et al. Surgical Management of Lower Urinary Tract Symptoms Attributed to Benign Prostatic Hyperplasia: AUA Guideline. J Urol. 2018;200(3):612-619.

3. Roehrborn CG. Benign prostatic hyperplasia: an overview. Rev Urol. 2005;7 Suppl 9:S3-S14.

4. McVary KT, Roehrborn CG, Avins AL, et al. Update on AUA guideline on the management of benign prostatic hyperplasia. J Urol. 2011;185(5):1793-803.

5. Reich O, Gratzke C, Bachmann A, et al. Morbidity, mortality and early outcome of transurethral resection of the prostate: a prospective multicenter evaluation of 10,654 patients. J Urol. 2008;180(1):246-9.

6. Gilling PJ, Aho TF, Frampton CM, King CJ, Fraundorfer MR. Holmium laser enucleation of the prostate: results at 6 years. Eur Urol. 2008;53(4):744-9.

7. Bachmann A, Tubaro A, Barber N, et al. 180-W XPS GreenLight laser vaporisation versus transurethral resection of the prostate for the treatment of benign prostatic obstruction: 6-month safety and efficacy results of a European Multicentre Randomised Trial--the GOLIATH study. Eur Urol. 2014;65(5):931-42.

8. Cornu JN, Ahyai S, Bachmann A, et al. A Systematic Review and Meta-analysis of Functional Outcomes and Complications Following Transurethral Procedures for Lower Urinary Tract Symptoms Resulting from Benign Prostatic Obstruction: An Update. Eur Urol. 2015;67(6):1066-96.
"""

    try:
        logger.info("🧪 Starting Complete Pipeline Test (F1→F2→F3→F4)")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        # Step 1: F2 Parser
        logger.info("📄 Step 1: Testing F2 Markdown Parser")
        
        def progress_callback(progress, message):
            logger.info(f"  Progress: {progress:.1%} - {message}")
        
        parser_output = parse_markdown_content(
            content=test_content,
            template_type="Público Médico",
            enable_llm=False,  # Disable for testing
            gemini_api_key="",
            progress_callback=progress_callback
        )
        
        if not parser_output.success:
            raise Exception(f"F2 parsing failed: {parser_output.error_message}")
        
        logger.info(f"✅ F2 Parser: {len(parser_output.slides)} slides generated")
        
        # Step 2: F3 Template Application
        logger.info("🎨 Step 2: Testing F3 Template Application")
        
        orchestrator = TemplateOrchestrator()
        
        # Test both template types
        for template_type in ["medico", "leigo"]:
            logger.info(f"  Testing template: {template_type}")
            
            template_application = orchestrator.process_presentation(
                parser_output=parser_output,
                template_type=template_type
            )
            
            if not template_application.formatted_slides:
                raise Exception(f"F3 template application failed for {template_type}")
            
            logger.info(f"✅ F3 Template ({template_type}): {len(template_application.formatted_slides)} formatted slides")
            
            # Step 3: F4 PPTX Generation
            logger.info(f"📊 Step 3: Testing F4 PPTX Generation ({template_type})")
            
            # Create output directory
            output_path = Path(__file__).parent / "test_output"
            output_path.mkdir(exist_ok=True)
            
            # Progress tracking for F4
            def f4_progress_callback(progress):
                percentage = progress.get_percentage()
                phase = progress.current_phase
                current = progress.current_slide
                total = progress.total_slides
                
                if current > 0:
                    logger.info(f"  F4 Progress: {percentage:.1f}% - {phase} ({current}/{total})")
                else:
                    logger.info(f"  F4 Progress: {percentage:.1f}% - {phase}")
            
            # Generate PPTX
            pptx_result = generate_presentation(
                template_application=template_application,
                output_path=output_path,
                auto_open=False,  # Don't open during testing
                max_slides_per_file=20,  # Small limit to test division
                progress_callback=f4_progress_callback
            )
            
            if not pptx_result.success:
                error_msg = "F4 PPTX generation failed"
                if pptx_result.errors:
                    error_msg += f": {pptx_result.errors[0].error_message}"
                raise Exception(error_msg)
            
            # Report F4 results
            files_count = len(pptx_result.files)
            total_slides = pptx_result.total_slides
            processing_time = pptx_result.processing_time
            division_applied = pptx_result.division_applied
            
            logger.info(f"✅ F4 PPTX Generation ({template_type}):")
            logger.info(f"   • Files generated: {files_count}")
            logger.info(f"   • Total slides: {total_slides}")
            logger.info(f"   • Processing time: {processing_time:.2f}s")
            logger.info(f"   • Division applied: {division_applied}")
            
            # List generated files
            for i, file_info in enumerate(pptx_result.files, 1):
                size_mb = file_info.file_size / (1024 * 1024)
                logger.info(f"   • File {i}: {file_info.filename} ({size_mb:.1f}MB, {file_info.slide_count} slides)")
        
        # Complete pipeline timing
        total_time = time.time() - start_time
        
        logger.info("=" * 60)
        logger.info("🎉 COMPLETE PIPELINE TEST SUCCESSFUL!")
        logger.info(f"⏱️  Total processing time: {total_time:.2f} seconds")
        logger.info(f"📁 Output directory: {output_path}")
        logger.info("=" * 60)
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Complete pipeline test failed: {e}", exc_info=True)
        return False

def test_system_requirements():
    """Test system requirements for F4"""
    
    logger.info("🔧 Testing System Requirements")
    
    try:
        from pptx_generator.main_orchestrator import PPTXOrchestrator
        
        orchestrator = PPTXOrchestrator()
        requirements = orchestrator.validate_system_requirements()
        
        logger.info("System Requirements Status:")
        for key, value in requirements.items():
            status = "✅" if value else "❌"
            if isinstance(value, bool):
                logger.info(f"  {status} {key}: {'OK' if value else 'FAIL'}")
            else:
                logger.info(f"  • {key}: {value}")
        
        return requirements["overall_status"] == "ready"
        
    except Exception as e:
        logger.error(f"Error testing system requirements: {e}")
        return False

def main():
    """Main test function"""
    
    print("🧪 Complete Pipeline Test: F1 → F2 → F3 → F4")
    print("Testing the full Markdown to PowerPoint generation workflow")
    print("=" * 70)
    
    # Test system requirements first
    system_ready = test_system_requirements()
    
    if not system_ready:
        print("⚠️  System requirements not fully met, but continuing with test...")
    
    # Run complete pipeline test
    success = test_complete_pipeline()
    
    print("=" * 70)
    if success:
        print("✅ ALL TESTS PASSED! Complete pipeline is working correctly.")
        print("🎯 The MD to PowerPoint Generator is ready for use!")
    else:
        print("❌ TESTS FAILED! Check the logs for details.")
        sys.exit(1)

if __name__ == "__main__":
    main()