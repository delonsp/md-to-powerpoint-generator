# Feature Breakdown F2: Parser Markdown Básico

## Visão Geral da Funcionalidade

**ID da Funcionalidade**: F2 - Parser Markdown Básico  
**Propósito**: Criar um sistema inteligente de processamento de Markdown que combina parsing tradicional com análise semântica via LLM (Google Gemini 2.5 Flash) para otimizar a estrutura de slides especificamente para conteúdo médico-científico.

**Contexto de Uso**: Processamento de conteúdo Markdown consistente gerado por LLMs, com foco em apresentações médicas que requerem divisão inteligente de conceitos, formatação especializada e processamento automático de referências bibliográficas.

## Fluxos de Usuário Detalhados

### Fluxo Principal - Processamento Inteligente

1. **Recepção de Dados**
   - Recebe Markdown pré-validado da F1
   - Carrega configurações de API Gemini
   - Inicia pipeline de processamento assíncrono

2. **Análise Estrutural Básica**
   - Identifica separadores definitivos (`---`)
   - Mapeia hierarquia de headers (##, ###, ####)
   - Detecta bullets e listas numeradas
   - Extrai placeholders de imagem

3. **Análise Semântica LLM**
   - Envia seções para Google Gemini 2.5 Flash
   - Solicita análise de divisão conceitual
   - Identifica pontos naturais de quebra
   - Sugere reorganização de conteúdo denso

4. **Sistema de Aprovação de Sugestões**
   - Modal simples: "LLM sugere dividir 'Mecanismos' em 4 slides. Aceitar?"
   - Preview lado-a-lado: original vs sugerido
   - Aprovação individual por seção

5. **Processamento de Referências**
   - Extração automática de citações
   - Reformatação para padrão Vancouver
   - Criação de slide "Referências" ao final
   - Conversão PMIDs em links clicáveis

6. **Geração de Estrutura Final**
   - Criação de objeto estruturado para F4
   - Metadados de processamento
   - Validação de integridade

### Fluxo Alternativo - Fallback Parser Básico

1. **Detecção de Falha LLM**
   - Timeout de API Gemini (60 segundos)
   - Quota excedida ou erro de conectividade
   - Fallback automático sem interrupção

2. **Processamento Básico**
   - Divisão apenas nos separadores `---`
   - Manutenção de bullets originais
   - Processamento básico de referências
   - Estrutura simplificada para F4

3. **Notificação Transparente**
   - Aviso discreto: "Processamento simplificado usado"
   - Funcionalidade completa mantida
   - Qualidade reduzida mas funcional

### Fluxo de Erro - Markdown Inadequado

1. **Validação Avançada**
   - Verificação de estrutura para análise LLM
   - Detecção de problemas específicos
   - Erro detalhado para F1

2. **Feedback Específico**
   - Identificação de seções problemáticas
   - Sugestões de correção estrutural
   - Retorno para ajustes no LLM fonte

## Componentes UI/UX e Interações

### Sistema de Progresso Detalhado

```
┌─────────────────────────────────────────────────────────┐
│ Processando Apresentação...                             │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ ✓ Estrutura básica analisada (12 seções)               │
│ ⏳ Analisando com IA: Seção 3/12 - "Mecanismos"        │
│ ⏸ Aguardando aprovação de sugestões...                  │
│ ⏸ Processando referências...                            │
│                                                         │
│ ████████████░░░░░░░░░ 65%                               │
└─────────────────────────────────────────────────────────┘
```

### Modal de Aprovação de Sugestões

```
┌─────────────────────────────────────────────────────────┐
│ Sugestão de Otimização                                  │
├─────────────────────────────────────────────────────────┤
│                                                         │
│ A IA sugere dividir "Mecanismos Moleculares" em 4      │
│ slides separados para melhor compreensão:              │
│                                                         │
│ ┌─────────────────┐  ┌─────────────────┐                │
│ │ ORIGINAL        │  │ SUGERIDO        │                │
│ │                 │  │                 │                │
│ │ ## Mecanismos   │  │ ## Mecanismo 1  │                │
│ │ - Item 1        │  │ - Item 1        │                │
│ │ - Item 2        │  │                 │                │
│ │ - Item 3        │  │ ## Mecanismo 2  │                │
│ │ - Item 4        │  │ - Item 2        │                │
│ └─────────────────┘  └─────────────────┘                │
│                                                         │
│              [Aceitar]    [Manter Original]             │
└─────────────────────────────────────────────────────────┘
```

### Feedback de Status Específico

**Estados do Parser:**
- "Analisando estrutura básica..."
- "Consultando IA: Seção X de Y"
- "Aguardando aprovação de sugestões..."
- "Processando referências Vancouver..."
- "Gerando estrutura final..."
- "Fallback: Usando parser básico"

## Modelos de Dados e Relacionamentos

### Entrada do Parser
```javascript
interface ParserInput {
  markdownContent: string
  templateType: 'medico' | 'leigo'
  geminiApiKey: string
  processingOptions: {
    enableLLMAnalysis: boolean
    autoApproveSimpleSuggestions: boolean
    fallbackOnError: boolean
  }
}
```

### Análise LLM
```javascript
interface LLMAnalysis {
  sectionId: string
  originalContent: string
  suggestions: {
    type: 'split' | 'reorganize' | 'simplify'
    description: string
    suggestedStructure: SlideStructure[]
    confidence: number
  }[]
  processingTime: number
  tokensUsed: number
}
```

### Estrutura de Slide Processada
```javascript
interface ProcessedSlide {
  id: string
  title: string
  content: string[]
  type: 'titulo' | 'conteudo' | 'referencias'
  sourceSection: string
  llmOptimized: boolean
  images: {
    placeholder: string
    description: string
    suggestedDimensions: {width: number, height: number}
  }[]
}
```

### Referências Processadas
```javascript
interface Reference {
  id: string
  originalText: string
  vancouverFormat: string
  pmid?: string
  pmidLink?: string
  type: 'journal' | 'book' | 'conference' | 'other'
}
```

### Resultado Final
```javascript
interface ParserOutput {
  slides: ProcessedSlide[]
  references: Reference[]
  metadata: {
    totalSlides: number
    llmOptimizations: number
    processingTime: number
    fallbackUsed: boolean
    geminiTokensUsed: number
  }
  warnings: string[]
}
```

## Requisitos de API/Serviços

### Integração Google Gemini 2.5 Flash

**Configuração da API:**
```javascript
interface GeminiConfig {
  apiKey: string
  model: 'gemini-2.5-flash'
  timeout: 60000  // 60 segundos
  maxTokensPerRequest: 8000
  temperature: 0.1  // Baixa criatividade, alta consistência
}
```

**Prompt Template para Análise:**
```
Analise o seguinte conteúdo de apresentação médica em Markdown e sugira otimizações para divisão em slides:

CONTEÚDO:
{markdownSection}

CRITÉRIOS:
1. Cada slide deve ter máximo 7 bullets
2. Conceitos complexos devem ser divididos logicamente
3. Manter hierarquia científica
4. Preservar terminologia médica

RESPOSTA EM JSON:
{
  "suggestions": [
    {
      "type": "split|reorganize",
      "reason": "explicação breve",
      "newStructure": ["slide1_content", "slide2_content"]
    }
  ]
}
```

### Serviços Internos

**GeminiService:**
- `analyzeSection(content: string): Promise<LLMAnalysis>`
- `validateApiKey(): Promise<boolean>`
- `getUsageStats(): TokenUsage`

**ReferenceProcessor:**
- `extractReferences(content: string): Reference[]`
- `formatVancouver(ref: Reference): string`
- `generatePMIDLinks(pmids: string[]): string[]`

**StructureOptimizer:**
- `applyLLMSuggestions(suggestions: LLMAnalysis[]): ProcessedSlide[]`
- `validateSlideStructure(slides: ProcessedSlide[]): ValidationResult`

## Considerações Técnicas

### Stack Tecnológico

**Parser Base:**
- `marko`: Parser Markdown robusto
- `markdown-it`: Alternativa com plugins extensíveis
- Regex customizados para padrões médicos específicos

**Integração LLM:**
- Google Generative AI SDK
- Axios/fetch para calls HTTP
- Rate limiting e retry logic

**Processamento Assíncrono:**
- Web Workers para não bloquear UI
- Promise chains com error handling
- Progress callbacks para feedback

### Arquitetura de Processamento

```
MarkdownInput
├── StructuralParser (básico, síncrono)
├── LLMAnalyzer (Gemini, assíncrono)
├── SuggestionManager (interface aprovação)
├── ReferenceExtractor (automático)
└── OutputGenerator (estrutura final)
```

### Performance e Otimização

**Cache Strategy:**
- Hash MD5 do conteúdo como chave
- Cache de análises LLM por 24h
- Invalidação automática em updates

**Rate Limiting:**
- Máximo 10 requests/minuto para Gemini
- Queue system para múltiplas seções
- Backoff exponencial em erros

**Memory Management:**
- Processamento em chunks de 2000 chars
- Garbage collection de objetos temporários
- Streaming de grandes documentos

## Casos Extremos e Tratamento de Erros

### Cenários de Erro LLM

**API Timeout (60s):**
- Fallback automático para parser básico
- Log de timeout para análise
- Notificação discreta ao usuário

**Quota Excedida:**
- Detecção via response headers
- Fallback imediato
- Sugestão de configuração de billing

**Resposta Malformada:**
- Validação JSON das sugestões
- Retry com prompt simplificado
- Fallback se múltiplas falhas

**Conectividade:**
- Detecção de rede offline
- Cache de últimas análises
- Modo offline com parser básico

### Validação de Conteúdo

**Markdown Incompatível:**
- Detecção de caracteres problemáticos
- Sanitização automática básica
- Erro específico se irrecuperável

**Conteúdo Muito Grande:**
- Limite de 50.000 caracteres por seção
- Divisão automática em chunks
- Processamento paralelo limitado

**Estrutura Inadequada:**
- Verificação de hierarquia lógica
- Detecção de headers órfãos
- Sugestões de correção estrutural

### Estratégias de Recuperação

**Processamento Parcial:**
- Sucesso por seção independente
- Combinação de LLM + básico
- Metadados de quais seções falharam

**Configuração Dinâmica:**
- Desabilitar LLM temporariamente
- Ajuste automático de timeouts
- Modo degradado configurável

## Dependências com Outras Funcionalidades

### F1 - Interface Simples

**Dados Recebidos:**
- String Markdown pré-validada
- Tipo de público selecionado
- Configurações de processamento

**Feedback Enviado:**
- Progress updates detalhados
- Requests de aprovação de sugestões
- Notificações de fallback

**Estados Comunicados:**
- "Processando com IA..."
- "Aguardando aprovação..."
- "Finalizando estrutura..."

### F3 - Templates Diferenciados

**Informações Fornecidas:**
- Tipo de público para template
- Metadados de estrutura (num slides, etc.)
- Preferências de formatação médica

**Dados Utilizados:**
- Configurações de design por público
- Limites de conteúdo por slide
- Estilos específicos por tipo

### F4 - Geração PPTX

**Estrutura Entregue:**
- Array de slides processados
- Referências formatadas Vancouver
- Metadados de geração

**Formatação Específica:**
- Placeholders dimensionados
- Hierarquia preservada
- Links PMID funcionais

## Considerações de Implementação

### Fases de Desenvolvimento

**Fase 1: Parser Básico**
- Estrutura fundamental sem LLM
- Processamento de separadores e headers
- Extração básica de referências

**Fase 2: Integração LLM**
- Conexão com Gemini API
- Sistema de sugestões simples
- Fallback automático

**Fase 3: Interface de Aprovação**
- Modal de sugestões
- Preview lado-a-lado
- Configurações de automatização

**Fase 4: Otimizações**
- Cache inteligente
- Performance tuning
- Métricas de qualidade

### Configurações Avançadas

**Arquivo de Configuração:**
```json
{
  "gemini": {
    "apiKey": "configurável_em_settings",
    "timeout": 60000,
    "maxRetries": 3
  },
  "processing": {
    "enableLLMByDefault": true,
    "autoApproveSimple": false,
    "maxSlidesPerSection": 5
  },
  "references": {
    "vancouverStyle": true,
    "includePMIDLinks": true,
    "autoDetectDOI": true
  }
}
```

**Configurabilidade:**
- Aggressividade da divisão LLM
- Threshold de aprovação automática
- Timeout customizado por usuário

### Limitações Técnicas

**Dependências Externas:**
- Requer conectividade para Gemini
- Sujeito a rate limits da API
- Custos por token processado

**Complexidade de Configuração:**
- Requer API key Google válida
- Setup inicial mais complexo
- Debugging de integrações LLM

**Variabilidade de Resultado:**
- Sugestões podem variar entre execuções
- Qualidade dependente do prompt engineering
- Necessita validação constante

## Abordagem de Testes

### Testes de Parser Básico

**Casos de Teste Estruturais:**
1. Headers hierárquicos mistos (##, ###, ####)
2. Separadores `---` como quebras
3. Bullets mistos (`-` e numerados)
4. Placeholders de imagem variados

**Conteúdo Real:**
- Exemplo LDN fornecido pelo Dr. Alain
- Variações de estrutura médica
- Apresentações com 20, 50, 100+ slides

### Testes de Integração LLM

**Cenários de Sucesso:**
- Análise completa com sugestões aplicadas
- Preview e aprovação manual
- Cache funcionando corretamente

**Cenários de Falha:**
- Timeout da API Gemini
- Resposta malformada JSON
- Quota excedida

**Performance:**
- Tempo de processamento <2min para 100 slides
- Memory usage estável
- Thread não bloqueia UI

### Testes de Referências

**Extração Vancouver:**
- Citações em formatos variados
- PMIDs válidos e inválidos
- Links funcionais gerados

**Validação de Output:**
- Slide referências ao final
- Formatação consistente
- Numeração correta

### Critérios de Aceitação

**Funcionalidade Core:**
- 100% das apresentações processadas (básico ou LLM)
- Fallback transparente em <5 segundos
- Estrutura válida para F4 sempre gerada

**Qualidade LLM:**
- 80% das sugestões aprovadas pelo Dr. Alain
- Melhoria subjetiva na divisão de slides
- Tempo total <3 minutos para apresentações complexas

**Robustez:**
- Zero falhas fatais em processamento
- Degradação graciosa em todos os cenários
- Logs adequados para debugging