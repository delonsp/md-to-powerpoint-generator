#!/usr/bin/env python3
"""
Teste da integração com Gemini API
Testa se a API key está funcionando corretamente
"""

import sys
import os
from pathlib import Path

# Carregar variáveis de ambiente
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✓ Variáveis de ambiente carregadas do .env")
except ImportError:
    print("⚠ python-dotenv não instalado")

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_gemini_connection():
    """Teste básico de conexão com Gemini"""
    
    print("\n🧪 Testando integração com Gemini API")
    print("=" * 50)
    
    # Verificar se API key está disponível
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ API key não encontrada em GEMINI_API_KEY")
        return False
    
    print(f"✓ API key encontrada: {api_key[:8]}...")
    
    try:
        # Testar importação do GeminiService
        from parser.gemini_service import GeminiService
        print("✓ GeminiService importado com sucesso")
        
        # Criar instância do serviço
        gemini = GeminiService(api_key=api_key, timeout=30, max_retries=2)
        print("✓ GeminiService criado")
        
        # Verificar se está disponível
        if not gemini.is_available():
            print("❌ Gemini service não está disponível")
            return False
        
        print("✓ Gemini service disponível")
        
        # Testar validação da API key
        print("⏳ Validando API key...")
        if gemini.validate_api_key():
            print("✅ API key válida!")
            return True
        else:
            print("❌ API key inválida ou problema de conectividade")
            return False
            
    except Exception as e:
        print(f"❌ Erro durante teste: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_gemini_analysis():
    """Teste de análise de seção com Gemini"""
    
    print("\n🔍 Testando análise de conteúdo")
    print("=" * 50)
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ API key não disponível")
        return False
    
    try:
        from parser.gemini_service import GeminiService
        from parser.models import SectionInfo
        
        # Criar seção de teste
        test_section = SectionInfo(
            title="Hiperplasia Benigna da Próstata",
            level=2,
            line_start=1,
            line_end=20,
            content="""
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
            """.strip()
        )
        
        # Testar análise
        gemini = GeminiService(api_key=api_key)
        print("⏳ Analisando seção de teste...")
        
        analysis = gemini.analyze_section(test_section, template_type="medico")
        
        if analysis.success:
            print("✅ Análise realizada com sucesso!")
            print(f"   • Sugestões encontradas: {len(analysis.suggestions)}")
            print(f"   • Tempo de processamento: {analysis.processing_time:.2f}s")
            print(f"   • Tokens utilizados: {analysis.tokens_used}")
            
            # Mostrar primeira sugestão se houver
            if analysis.suggestions:
                first_suggestion = analysis.suggestions[0]
                print(f"   • Tipo da sugestão: {first_suggestion.suggestion_type.value}")
                print(f"   • Confiança: {first_suggestion.confidence:.2f}")
                print(f"   • Razão: {first_suggestion.reason[:100]}...")
            
            return True
        else:
            print(f"❌ Análise falhou: {analysis.error_message}")
            return False
            
    except Exception as e:
        print(f"❌ Erro durante análise: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_complete_pipeline():
    """Teste do pipeline completo F2 com Gemini"""
    
    print("\n🔄 Testando pipeline F2 completo")
    print("=" * 50)
    
    try:
        from parser.main_parser import parse_markdown_content
        
        # Conteúdo de teste
        test_content = """
# Hiperplasia Benigna da Próstata (HBP)

## Introdução
A hiperplasia benigna da próstata (HBP) é uma condição comum em homens acima dos 50 anos.

### Epidemiologia
- Prevalência aumenta com a idade
- 50% dos homens aos 60 anos
- 90% dos homens aos 85 anos

## Desenvolvimento

### Fisiopatologia
A HBP resulta de um processo complexo:

- Dihidrotestosterona (DHT) é o andrógeno principal
- Conversão da testosterona pela 5α-redutase
- Hiperplasia das células epiteliais e estromais

### Diagnóstico
- Anamnese detalhada (IPSS)
- Toque retal
- PSA total

### Tratamento
- Alfa-bloqueadores
- Inibidores da 5α-redutase
- Cirurgia quando indicado

## Conclusões
A HBP requer abordagem individualizada baseada nos sintomas e impacto na qualidade de vida.

## Referências
1. Gravas S, et al. EAU Guidelines on LUTS. European Association of Urology; 2023.
        """.strip()
        
        def progress_callback(progress, message):
            print(f"   {progress:.1%} - {message}")
        
        print("⏳ Executando parse completo com Gemini...")
        
        # Parse com LLM habilitado
        result = parse_markdown_content(
            content=test_content,
            template_type="Público Médico",
            enable_llm=True,
            gemini_api_key=os.getenv("GEMINI_API_KEY"),
            progress_callback=progress_callback
        )
        
        if result.success:
            print("✅ Pipeline F2 executado com sucesso!")
            print(f"   • Slides gerados: {len(result.slides)}")
            if hasattr(result.metadata, 'llm_enabled'):
                print(f"   • LLM habilitado: {result.metadata.llm_enabled}")
            else:
                print("   • LLM habilitado: True (inferido)")
            print(f"   • Referências: {len(result.references)}")
            if hasattr(result.metadata, 'gemini_tokens_used'):
                print(f"   • Tokens Gemini: {result.metadata.gemini_tokens_used}")
            
            return True
        else:
            print(f"❌ Pipeline falhou: {result.error_message}")
            return False
            
    except Exception as e:
        print(f"❌ Erro no pipeline: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Função principal de teste"""
    
    print("🧪 Teste de Integração Gemini API")
    print("MD to PowerPoint Generator")
    print("=" * 60)
    
    tests = [
        ("Conexão básica", test_gemini_connection),
        ("Análise de conteúdo", test_gemini_analysis),
        ("Pipeline F2 completo", test_complete_pipeline)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🔄 Executando: {test_name}")
        try:
            success = test_func()
            results.append((test_name, success))
            if success:
                print(f"✅ {test_name}: PASSOU")
            else:
                print(f"❌ {test_name}: FALHOU")
        except Exception as e:
            print(f"❌ {test_name}: ERRO - {e}")
            results.append((test_name, False))
    
    # Resumo final
    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES:")
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASSOU" if success else "❌ FALHOU"
        print(f"   {test_name}: {status}")
        if success:
            passed += 1
    
    print(f"\nResultado: {passed}/{len(results)} testes passaram")
    
    if passed == len(results):
        print("🎉 TODOS OS TESTES PASSARAM! Gemini API está funcionando corretamente.")
        return True
    else:
        print("⚠️  ALGUNS TESTES FALHARAM. Verifique a configuração.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)