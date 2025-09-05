# Feature Breakdown F4: Geração PPTX

## Visão Geral da Funcionalidade

**ID da Funcionalidade**: F4 - Geração PPTX  
**Propósito**: Motor final de geração que transforma a estrutura de slides processada (F2) com templates aplicados (F3) em arquivos PowerPoint profissionais, incluindo divisão automática para apresentações grandes, placeholders dimensionados e abertura automática dos arquivos gerados.

**Contexto de Uso**: Sistema de geração python-pptx que processa apresentações médicas de 15-300+ slides, salvando com timestamp, dividindo automaticamente quando necessário e abrindo todos os arquivos simultaneamente para uso imediato.

## Fluxos de Usuário Detalhados

### Fluxo Principal - Geração Padrão (<100 slides)

1. **Inicialização da Geração**
   - Recebe estrutura processada de F2
   - Aplica configurações de template de F3
   - Cria slide master personalizado baseado no template
   - Gera timestamp para nomenclatura

2. **Criação do Slide Master**
   - Configura layout base com template selecionado
   - Define estilos de título, conteúdo e bullets
   - Aplica cores, fontes e espaçamentos
   - Cria placeholders padronizados para imagens

3. **Geração Sequential de Slides**
   - Slide 1: Título automático "Dr. Alain Dutra - Urologia/Medicina Funcional"
   - Slides 2-N: Conteúdo estruturado de F2
   - Último slide: Referências Vancouver processadas
   - Aplicação consistente do slide master

4. **Processamento de Elementos**
   - Headers: Formatação baseada no template
   - Bullets: Aplicação de estilos hierárquicos
   - Placeholders: Criação de caixas 16:9 padronizadas
   - Referências: Links PMID clicáveis

5. **Salvamento e Abertura**
   - Salva com nome timestamped
   - Lembra localização para próximas gerações
   - Abre arquivo automaticamente no PowerPoint
   - Feedback de conclusão com caminho

### Fluxo Complexo - Divisão Automática (>100 slides)

1. **Detecção de Divisão Necessária**
   - Identifica apresentação >100 slides
   - Analisa estrutura para pontos de divisão inteligente
   - Move slide "Referências" para última parte automaticamente

2. **Algoritmo de Divisão Inteligente**
   - Primeira prioridade: Respeitar fim de seções principais
   - Segunda prioridade: Evitar quebrar casos clínicos
   - Terceira prioridade: Divisão no slide mais próximo de 100

3. **Geração Múltipla Coordenada**
   - Cria múltiplos arquivos numerados sequencialmente
   - Parte 1: Inclui slide título
   - Partes 2-N: Iniciam direto no conteúdo
   - Última parte: Sempre inclui referências

4. **Nomenclatura e Organização**
   - Formato: "MedFunc_YYYYMMDD_HHMMSS_ParteX.pptx"
   - Numeração automática: Parte1, Parte2, Parte3...
   - Metadados consistentes entre arquivos

5. **Abertura Simultânea**
   - Abre todos os arquivos gerados simultaneamente
   - PowerPoint gerencia múltiplas instâncias
   - Usuário acessa apresentação completa imediatamente

### Fluxo de Erro - Falha Durante Geração

1. **Detecção de Erro**
   - Monitora cada slide individual
   - Captura erros específicos (formatação, memória, etc.)
   - Identifica ponto exato da falha

2. **Salvamento Parcial**
   - Salva slides processados até o ponto de erro
   - Arquivo parcial com sufixo "_PARCIAL"
   - Preserva todo trabalho realizado

3. **Feedback Específico**
   - Mensagem de erro detalhada na interface
   - Identificação do slide problemático
   - Sugestão de correção no conteúdo MD original

4. **Recuperação**
   - Usuário corrige problema no LLM fonte
   - Reinicia geração do ponto de falha
   - Mantém slides já processados

## Componentes UI/UX e Interações

### Barra de Progresso Detalhada

```
┌─────────────────────────────────────────────────────────┐
│ Gerando Apresentação...                                 │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ ✓ Slide master criado (Template: Público Médico)       │
│ ✓ Slide título gerado                                  │
│ ⏳ Processando slide 45 de 200 - Seção: Mecanismos     │
│ ⏸ Aplicando placeholders de imagem...                   │
│                                                         │
│ ████████████░░░░░░░░░ 60% - Parte 1 de 2               │
│                                                         │
│ Tempo estimado restante: 2 minutos                     │
└─────────────────────────────────────────────────────────┘
```

### Estados de Processamento

**Estados Específicos:**
- "Criando slide master personalizado..."
- "Processando slide X de Y - Seção: [Nome]"
- "Aplicando template [Médico/Leigo]..."
- "Gerando placeholders de imagem..."
- "Processando referências Vancouver..."
- "Dividindo em múltiplos arquivos..."
- "Salvando Parte X de Y..."
- "Abrindo arquivos gerados..."

### Feedback de Conclusão

```
┌─────────────────────────────────────────────────────────┐
│ ✓ Apresentação Gerada com Sucesso!                     │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ 3 arquivos gerados:                                     │
│ • MedFunc_20250905_143022_Parte1.pptx (78 slides)      │
│ • MedFunc_20250905_143022_Parte2.pptx (95 slides)      │
│ • MedFunc_20250905_143022_Parte3.pptx (47 slides)      │
│                                                         │
│ Localização: C:\Users\Alain\Documents\Apresentacoes    │
│                                                         │
│ Todos os arquivos foram abertos no PowerPoint.         │
│                                                         │
│                    [Nova Apresentação]                 │
└─────────────────────────────────────────────────────────┘
```

## Modelos de Dados e Relacionamentos

### Input de Geração
```javascript
interface GenerationInput {
  slides: ProcessedSlide[]  // De F2
  template: TemplateConfig  // De F3
  metadata: {
    totalSlides: number
    estimatedFiles: number
    hasReferences: boolean
  }
  settings: {
    outputPath: string
    timestamp: string
    autoOpen: boolean
  }
}
```

### Slide Master Personalizado
```javascript
interface CustomSlideMaster {
  templateId: 'medico' | 'leigo'
  titleLayout: {
    font: FontConfig
    colors: ColorScheme
    positioning: LayoutPositions
  }
  contentLayout: {
    headerStyle: TextStyle
    bulletStyles: BulletStyle[]
    imagePlaceholders: PlaceholderConfig
  }
  footerLayout: {
    includeSlideNumber: boolean
    customText: string
  }
}
```

### Configuração de Placeholder
```javascript
interface PlaceholderConfig {
  dimensions: {
    width: number   // Baseado em 16:9
    height: number  // Calculado automaticamente
  }
  positioning: {
    x: number       // Centrado por padrão
    y: number       // Baseado no contexto do slide
  }
  styling: {
    borderColor: string
    borderWidth: number
    backgroundColor: string
    placeholderText: string
  }
}
```

### Arquivo de Saída
```javascript
interface GeneratedFile {
  filename: string
  fullPath: string
  slideRange: {
    start: number
    end: number
  }
  fileSize: number
  slideCount: number
  hasReferences: boolean
  isPartial: boolean
}
```

### Resultado de Geração
```javascript
interface GenerationResult {
  success: boolean
  files: GeneratedFile[]
  metadata: {
    totalSlides: number
    processingTime: number
    templatesApplied: string
    divisionApplied: boolean
  }
  errors: GenerationError[]
  warnings: string[]
}
```

## Requisitos de API/Serviços

### Integração python-pptx

**Biblioteca Principal:**
- `python-pptx 0.6.21+` para geração PPTX
- `Pillow` para processamento de placeholders
- `pathlib` para manipulação de caminhos

**Configuração de Apresentação:**
```python
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

# Criação com slide master personalizado
prs = Presentation()
slide_master = prs.slide_master
title_layout = slide_master.slide_layouts[0]
content_layout = slide_master.slide_layouts[1]
```

### Serviços Internos

**SlideMasterManager:**
- `createCustomMaster(template: TemplateConfig): SlideMaster`
- `applyMasterToSlide(slide: Slide, master: SlideMaster): void`
- `configurePlaceholders(slide: Slide): PlaceholderConfig[]`

**FileManager:**
- `generateTimestamp(): string`
- `createOutputPath(basePath: string, timestamp: string): string`
- `savePresentation(prs: Presentation, path: string): GeneratedFile`
- `openFileInPowerPoint(path: string): boolean`

**DivisionManager:**
- `calculateDivisionPoints(slides: ProcessedSlide[]): number[]`
- `splitSlidesIntelligently(slides: ProcessedSlide[], maxPerFile: number): SlideGroup[]`
- `moveReferencesToLastPart(slideGroups: SlideGroup[]): SlideGroup[]`

**ProgressManager:**
- `updateProgress(current: number, total: number, section: string): void`
- `estimateRemainingTime(startTime: Date, current: number, total: number): string`

## Considerações Técnicas

### Pipeline de Geração python-pptx

**Arquitetura de Processamento:**
```
Estrutura F2 + Template F3 →
Criação Slide Master →
Geração Sequential de Slides →
Aplicação de Formatação →
Divisão Inteligente (se necessário) →
Salvamento Múltiplo →
Abertura Automática
```

**Otimizações de Performance:**
- Criação slide master uma vez por template
- Batch processing de elementos similares
- Memory management para apresentações grandes
- Threading para operações de arquivo

### Algoritmo de Divisão Inteligente

**Lógica de Prioridades:**
1. **Divisão por Seção**: Busca fim de seções principais (Introdução, Desenvolvimento, etc.)
2. **Divisão por Tipo**: Evita quebrar casos clínicos, protocolos sequenciais
3. **Divisão Estrutural**: Usa separadores `---` como pontos preferenciais
4. **Divisão Numérica**: Último recurso - corte próximo ao slide 100

**Algoritmo Implementado:**
```python
def calculate_division_points(slides, max_per_file=100):
    division_points = []
    current_count = 0
    
    for i, slide in enumerate(slides):
        current_count += 1
        
        if current_count >= max_per_file:
            # Busca melhor ponto de divisão nos próximos 10 slides
            best_point = find_best_division_point(slides, i, i+10)
            division_points.append(best_point)
            current_count = 0
    
    return division_points
```

### Processamento de Placeholders

**Dimensionamento 16:9:**
- Largura padrão: 6 polegadas
- Altura calculada: 3.375 polegadas (16:9)
- Posicionamento centrado horizontalmente
- Posicionamento vertical baseado no contexto

**Implementação python-pptx:**
```python
def create_image_placeholder(slide, description):
    width = Inches(6)
    height = Inches(3.375)  # 16:9 ratio
    left = (slide.width - width) / 2
    top = Inches(2)  # Context-based
    
    placeholder = slide.shapes.add_textbox(left, top, width, height)
    placeholder.text = f"[{description}]"
    placeholder.fill.solid()
    placeholder.fill.fore_color.rgb = RGBColor(240, 240, 240)
```

### Gestão de Referências

**Processamento Vancouver:**
- Extração de referências de F2
- Reformatação automática para padrão Vancouver
- Criação de slide dedicado
- Links PMID clicáveis usando hyperlinks

**Movimentação para Última Parte:**
```python
def move_references_to_last_part(slide_groups):
    # Remove referências de todas as partes
    references_slide = extract_references_slide(slide_groups)
    
    # Adiciona à última parte
    if references_slide:
        slide_groups[-1].append(references_slide)
    
    return slide_groups
```

## Casos Extremos e Tratamento de Erros

### Cenários de Erro Durante Geração

**Erro de Memória (Apresentações >300 slides):**
- Detecção de uso excessivo de memória
- Salvamento automático do progresso atual
- Divisão forçada em arquivos menores
- Continuação do processamento

**Erro de Formatação (Slide específico):**
- Captura de erro no slide individual
- Salvamento de slides processados até o erro
- Log detalhado do problema
- Opção de pular slide problemático

**Erro de Permissão de Arquivo:**
- Detecção de problemas de escrita
- Solicitação de nova localização via dialog
- Retry automático na nova localização
- Atualização permanente da localização padrão

**Erro de Python-pptx:**
- Validação de biblioteca instalada
- Fallback para versão simplificada
- Log técnico para debugging
- Sugestões de correção

### Estratégias de Recuperação

**Salvamento Parcial Inteligente:**
```python
def save_partial_presentation(slides_processed, error_info):
    filename = f"{base_filename}_PARCIAL_{timestamp}.pptx"
    
    # Salva slides processados
    partial_prs = create_presentation(slides_processed)
    
    # Adiciona slide de aviso sobre parcialidade
    warning_slide = add_warning_slide(partial_prs, error_info)
    
    return save_presentation(partial_prs, filename)
```

**Continuação de Processamento:**
- Detecta arquivos parciais existentes
- Oferece opção de continuar de onde parou
- Merge automático com novo conteúdo
- Validação de integridade final

### Validação de Integridade

**Verificações Pós-Geração:**
- Contagem de slides gerados vs esperados
- Validação de formatação aplicada
- Verificação de placeholders criados
- Teste de abertura de arquivo

**Correção Automática:**
- Re-aplicação de formatação inconsistente
- Recreação de placeholders malformados
- Regeneração de slides com erro
- Validação final antes da entrega

## Dependências com Outras Funcionalidades

### F1 - Interface Simples

**Dados Recebidos:**
- Configurações de saída (localização, preferências)
- Controle de progresso (callbacks)
- Triggers de geração

**Feedback Enviado:**
- Updates de progresso detalhados
- Notificações de conclusão
- Caminhos de arquivos gerados

### F2 - Parser Markdown Básico

**Estrutura Utilizada:**
- Array de slides processados
- Metadados de estrutura
- Referências extraídas
- Placeholders de imagem

**Dependências Críticas:**
- Estrutura válida e consistente
- Headers bem formatados
- Bullets organizados hierarquicamente

### F3 - Templates Diferenciados

**Configurações Aplicadas:**
- Template visual selecionado
- Configurações de cores e fontes
- Layout e espaçamentos
- Slide título personalizado

**Integração:**
- Slide master baseado no template
- Aplicação consistente de estilos
- Formatação específica por elemento

## Considerações de Implementação

### Ordem de Desenvolvimento

**Fase 1: Geração Básica**
- Criação de slides simples
- Aplicação de template básico
- Salvamento com timestamp
- Abertura automática

**Fase 2: Divisão Inteligente**
- Algoritmo de divisão por seções
- Geração de múltiplos arquivos
- Movimentação de referências
- Nomenclatura sequencial

**Fase 3: Placeholders e Formatação**
- Criação de placeholders 16:9
- Formatação avançada de conteúdo
- Links PMID clicáveis
- Slide master personalizado

**Fase 4: Robustez e Erros**
- Tratamento de erros específicos
- Salvamento parcial
- Recuperação de falhas
- Validação de integridade

### Estrutura de Código

```python
class PPTXGenerator:
    def __init__(self, template_config, output_settings):
        self.template = template_config
        self.settings = output_settings
        self.slide_master = None
    
    def generate_presentation(self, slides_data):
        # Pipeline principal de geração
        pass
    
    def create_slide_master(self):
        # Criação do master personalizado
        pass
    
    def process_slides_batch(self, slides_batch):
        # Processamento em lotes
        pass
    
    def handle_division(self, slides, max_per_file):
        # Divisão inteligente
        pass
    
    def save_and_open(self, presentations):
        # Salvamento e abertura
        pass
```

### Configurações de Deployment

**Dependências Python:**
```
python-pptx>=0.6.21
Pillow>=8.0.0
pathlib2>=2.3.5  # Para compatibilidade
```

**Configurações de Sistema:**
- PowerPoint 2016+ recomendado para abertura
- 4GB RAM mínimo para apresentações >200 slides
- 500MB espaço livre para arquivos temporários

### Limitações Conhecidas

**Limitações python-pptx:**
- Algumas formatações avançadas não suportadas
- Performance degrada com >500 slides
- Dependente de fontes instaladas no sistema

**Limitações de Sistema:**
- Abertura automática requer PowerPoint instalado
- Múltiplos arquivos podem saturar memória
- Sincronização de abertura varia por sistema

## Abordagem de Testes

### Testes de Geração

**Cenários Básicos:**
1. Apresentação pequena (20 slides) - template médico
2. Apresentação média (80 slides) - template leigo
3. Apresentação grande (150 slides) - divisão automática
4. Apresentação muito grande (300 slides) - múltiplas divisões

**Elementos Específicos:**
- Slide título automático correto
- Placeholders 16:9 bem dimensionados
- Formatação consistente entre slides
- Referências na última parte

### Testes de Divisão

**Algoritmo de Divisão:**
- Divisão inteligente respeitando seções
- Movimentação correta de referências
- Nomenclatura sequencial adequada
- Abertura simultânea funcionando

### Testes de Robustez

**Cenários de Erro:**
- Falha no slide 150 de 200
- Erro de permissão de arquivo
- PowerPoint não instalado
- Conteúdo com caracteres especiais

**Performance:**
- Geração <3 minutos para 200 slides
- Memory usage estável
- Abertura automática <30 segundos

### Critérios de Aceitação

**Funcionalidade Core:**
- 100% das apresentações geradas com sucesso ou salvamento parcial
- Divisão automática funcionando corretamente
- Templates aplicados consistentemente
- Abertura automática em 95% dos casos

**Qualidade Visual:**
- Slides profissionais indistinguíveis de criação manual
- Placeholders bem posicionados e dimensionados
- Formatação médica adequada
- Slide título sempre correto

**Performance:**
- <3 minutos para apresentações de 200 slides
- <5 minutos para apresentações de 500 slides
- Memory usage estável durante toda operação
- Interface responsiva durante geração