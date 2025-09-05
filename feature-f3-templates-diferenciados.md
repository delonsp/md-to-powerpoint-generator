# Feature Breakdown F3: Templates Diferenciados

## Visão Geral da Funcionalidade

**ID da Funcionalidade**: F3 - Templates Diferenciados  
**Propósito**: Criar dois sistemas visuais distintos e otimizados para diferentes audiências médicas, aplicando automaticamente design profissional para público médico e design acessível para público leigo, incluindo slide título padrão personalizado.

**Contexto de Uso**: Sistema de templates aplicados automaticamente com base na seleção do dropdown F1, determinando toda a formatação visual que será utilizada por F4 na geração dos arquivos PPTX.

## Fluxos de Usuário Detalhados

### Fluxo Principal - Aplicação de Template

1. **Recepção de Configuração**
   - Recebe tipo de público selecionado da F1
   - Carrega configurações de template correspondente
   - Aplica configurações à estrutura processada por F2

2. **Geração de Slide Título**
   - Cria automaticamente slide inicial
   - Aplica formatação específica do template
   - Posiciona como primeiro slide da apresentação

3. **Aplicação de Formatação**
   - Define cores, fontes e layouts por tipo
   - Aplica estilos a headers, bullets e texto
   - Configura dimensões e posicionamento

4. **Preparação para Geração**
   - Entrega configurações completas para F4
   - Inclui especificações de formatação
   - Mantém consistência visual em toda apresentação

## Componentes UI/UX e Interações

### Template Público Médico

**Características Visuais:**
- **Cores Primárias**: Azul escuro (#1f3a5f), Cinza profissional (#2c3e50)
- **Cores Secundárias**: Branco (#ffffff), Cinza claro (#ecf0f1)
- **Fontes**: Calibri Light para títulos, Calibri Regular para conteúdo
- **Layout**: Design limpo, formal, com amplo espaço em branco

**Slide Título:**
```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│           Dr. Alain Dutra                               │
│        Urologia / Medicina Funcional                   │
│                                                         │
│                                                         │
│        [TÍTULO DA APRESENTAÇÃO]                         │
│                                                         │
│                                                         │
│               [DATA/EVENTO]                             │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**Formatação de Conteúdo:**
- Headers: Azul escuro, bold, tamanho 28pt
- Bullets: Círculos simples, texto 20pt
- Destaques: Bold em azul escuro
- Dados clínicos: Fonte monospace para números

### Template Público Leigo

**Características Visuais:**
- **Cores Primárias**: Verde suave (#27ae60), Azul claro (#3498db)
- **Cores Secundárias**: Bege claro (#f8f9fa), Verde pastel (#d5f4e6)
- **Fontes**: Segoe UI para títulos, Segoe UI Regular para conteúdo
- **Layout**: Design amigável, elementos arredondados, cores acolhedoras

**Slide Título:**
```
┌─────────────────────────────────────────────────────────┐
│                                                         │
│           Dr. Alain Dutra                               │
│        Urologia / Medicina Funcional                   │
│                                                         │
│                                                         │
│        [TÍTULO DA APRESENTAÇÃO]                         │
│                                                         │
│                                                         │
│            Informações para Pacientes                  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

**Formatação de Conteúdo:**
- Headers: Verde suave, medium weight, tamanho 26pt
- Bullets: Ícones amigáveis, texto 22pt
- Destaques: Cores suaves, não intimidantes
- Terminologia: Linguagem simplificada automaticamente

## Modelos de Dados e Relacionamentos

### Configuração de Template
```javascript
interface TemplateConfig {
  id: 'medico' | 'leigo'
  name: string
  slideTitle: {
    doctorName: string
    specialty: string
    subtitle: string
  }
  colors: {
    primary: string
    secondary: string
    background: string
    text: string
    accent: string
  }
  fonts: {
    title: FontConfig
    header: FontConfig
    body: FontConfig
    emphasis: FontConfig
  }
  layout: {
    margins: Margins
    spacing: number
    bulletStyle: 'circle' | 'square' | 'icon'
    headerAlignment: 'left' | 'center'
  }
}
```

### Templates Pré-definidos
```javascript
const TEMPLATE_MEDICO: TemplateConfig = {
  id: 'medico',
  name: 'Público Médico - Profissional',
  slideTitle: {
    doctorName: 'Dr. Alain Dutra',
    specialty: 'Urologia / Medicina Funcional',
    subtitle: ''  // Preenchido dinamicamente
  },
  colors: {
    primary: '#1f3a5f',
    secondary: '#2c3e50',
    background: '#ffffff',
    text: '#2c3e50',
    accent: '#3498db'
  },
  fonts: {
    title: { family: 'Calibri Light', size: 28, bold: true },
    header: { family: 'Calibri', size: 24, bold: true },
    body: { family: 'Calibri', size: 20, bold: false },
    emphasis: { family: 'Calibri', size: 20, bold: true }
  },
  layout: {
    margins: { top: 40, bottom: 40, left: 60, right: 60 },
    spacing: 12,
    bulletStyle: 'circle',
    headerAlignment: 'left'
  }
}

const TEMPLATE_LEIGO: TemplateConfig = {
  id: 'leigo',
  name: 'Público Leigo - Acessível',
  slideTitle: {
    doctorName: 'Dr. Alain Dutra',
    specialty: 'Urologia / Medicina Funcional',
    subtitle: 'Informações para Pacientes'
  },
  colors: {
    primary: '#27ae60',
    secondary: '#3498db',
    background: '#f8f9fa',
    text: '#2c3e50',
    accent: '#e74c3c'
  },
  fonts: {
    title: { family: 'Segoe UI', size: 26, bold: false },
    header: { family: 'Segoe UI', size: 22, bold: true },
    body: { family: 'Segoe UI', size: 22, bold: false },
    emphasis: { family: 'Segoe UI', size: 22, bold: true }
  },
  layout: {
    margins: { top: 50, bottom: 50, left: 70, right: 70 },
    spacing: 15,
    bulletStyle: 'icon',
    headerAlignment: 'center'
  }
}
```

## Requisitos de API/Serviços

### Serviços Internos

**TemplateManager:**
- `getTemplate(type: 'medico' | 'leigo'): TemplateConfig`
- `generateTitleSlide(template: TemplateConfig, title: string): SlideData`
- `applyTemplateToSlides(slides: ProcessedSlide[], template: TemplateConfig): FormattedSlide[]`

**SlideFormatter:**
- `formatHeader(text: string, template: TemplateConfig): FormattedText`
- `formatBullets(bullets: string[], template: TemplateConfig): FormattedBullet[]`
- `formatPlaceholder(image: ImagePlaceholder, template: TemplateConfig): FormattedImage`

### Estrutura de Dados de Saída

```javascript
interface FormattedSlide {
  id: string
  type: 'titulo' | 'conteudo' | 'referencias'
  template: TemplateConfig
  title: FormattedText
  content: FormattedElement[]
  background: ColorConfig
  layout: LayoutConfig
}

interface FormattedText {
  text: string
  font: FontConfig
  color: string
  alignment: 'left' | 'center' | 'right'
  spacing: number
}

interface FormattedBullet {
  text: string
  level: number
  style: BulletStyle
  formatting: FormattedText
}
```

## Considerações Técnicas

### Integração com python-pptx

**Mapeamento de Configurações:**
- Cores hex → RGB values para python-pptx
- Nomes de fontes → font families válidas
- Tamanhos pt → EMU units (English Metric Units)
- Espaçamentos → pixel/point conversions

**Templates PowerPoint Base:**
- Slide master personalizado por template
- Layout consistente entre slides
- Placeholders padronizados para imagens

### Aplicação Automática

**Pipeline de Template:**
```
Tipo Selecionado (F1) → 
Configuração Template (F3) → 
Aplicação à Estrutura (F2) → 
Geração PPTX (F4)
```

**Otimizações:**
- Templates pré-carregados em memória
- Cache de configurações frequentes
- Validação de fontes instaladas no sistema

## Casos Extremos e Tratamento de Erros

### Cenários de Configuração

**Fontes Não Instaladas:**
- Fallback para fontes sistema: Arial, Calibri
- Detecção automática de fontes disponíveis
- Aviso discreto sobre substituição

**Conflitos de Formatação:**
- Prioridade para configurações template
- Override manual quando necessário
- Validação de contraste de cores

**Slides Título Dinâmicos:**
- Detecção automática do título da apresentação
- Fallback para "Apresentação Médica" genérico
- Formatação automática para textos longos

## Dependências com Outras Funcionalidades

### F1 - Interface Simples
**Dados Recebidos:**
- Tipo de público selecionado
- Preferências básicas de usuário

### F2 - Parser Markdown Básico
**Dados Utilizados:**
- Estrutura de slides processada
- Metadados de conteúdo
- Tipo de elementos identificados

**Dados Fornecidos:**
- Configurações de formatação
- Especificações visuais por elemento

### F4 - Geração PPTX
**Configurações Entregues:**
- Template completo selecionado
- Slides formatados com especificações
- Slide título gerado automaticamente
- Configurações de layout e cores

## Considerações de Implementação

### Estrutura de Arquivos
```
templates/
├── medico.json       # Configurações público médico
├── leigo.json        # Configurações público leigo
└── base.json         # Configurações compartilhadas
```

### Configurabilidade Futura
- Templates personalizáveis via arquivo JSON
- Cores ajustáveis por usuário
- Fontes configuráveis por sistema
- Layouts alternativos

### Validação de Design
- Verificação de contraste adequado
- Validação de legibilidade
- Teste com diferentes tamanhos de conteúdo
- Compatibilidade com projetores

## Limitações Conhecidas

**Dependência do Sistema:**
- Fontes podem variar entre computadores
- Renderização pode diferir entre versões PowerPoint
- Cores podem variar entre monitores

**Flexibilidade Limitada:**
- Templates fixos sem customização runtime
- Sem preview de template antes da geração
- Alterações requerem regeneração completa

## Critérios de Aceitação

**Aplicação Correta:**
- Template correto aplicado baseado na seleção F1
- Slide título gerado automaticamente com dados corretos
- Formatação consistente em todos os slides
- Cores e fontes aplicadas conforme especificação

**Qualidade Visual:**
- Apresentações profissionais para público médico
- Design acessível e amigável para público leigo
- Legibilidade excelente em projeção
- Contraste adequado para leitura

**Integração:**
- Transição suave entre F2 → F3 → F4
- Sem perda de dados ou formatação
- Processamento rápido (<5 segundos)
- Compatibilidade total com geração PPTX