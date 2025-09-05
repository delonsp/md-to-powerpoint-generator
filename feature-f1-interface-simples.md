# Feature Breakdown F1: Interface Simples

## Visão Geral da Funcionalidade

**ID da Funcionalidade**: F1 - Interface Simples  
**Propósito**: Criar uma interface minimalista e otimizada para o workflow específico do Dr. Alain Dutra, focada exclusivamente em receber conteúdo Markdown via copy/paste e gerar apresentações PowerPoint de forma rápida e eficiente.

**Contexto de Uso**: Interface única para aplicativo desktop usado semanalmente, processando conteúdo Markdown pré-gerado por LLMs a partir de fontes médicas diversas.

## Fluxos de Usuário Detalhados

### Fluxo Principal - Geração de Apresentação Padrão

1. **Inicialização**
   - Usuário abre aplicativo
   - Interface carrega com dropdown "Público Médico" selecionado por padrão
   - Cursor posicionado automaticamente na área de texto
   - Última localização de salvamento carregada em memória

2. **Seleção de Template**
   - Usuário ajusta dropdown se necessário: "Público Médico" ou "Público Leigo"
   - Seleção determina template visual que será aplicado na geração

3. **Input de Conteúdo**
   - Usuário cola conteúdo Markdown na área de texto
   - Validação automática executa em background
   - Feedback visual de status de validação

4. **Validação e Preparação**
   - Sistema verifica estrutura mínima obrigatória:
     - Pelo menos um header de Introdução
     - Pelo menos um header de Desenvolvimento
     - Pelo menos um header de Conclusões
     - Pelo menos um header de Referências
   - Contagem estimada de slides exibida
   - Detecção se apresentação excederá 100 slides

5. **Geração**
   - Usuário clica "Gerar Apresentação"
   - Barra de progresso mostra "Processando slide X de Y"
   - Sistema gera arquivo(s) com timestamp no nome
   - Divisão automática se >100 slides com lógica inteligente

6. **Finalização**
   - Todos os arquivos gerados abrem automaticamente
   - Área de texto limpa automaticamente
   - Mensagem de confirmação com localização dos arquivos
   - Interface pronta para próximo uso

### Fluxo Alternativo - Apresentação com Múltiplos Arquivos

1. **Detecção de Conteúdo Extenso**
   - Sistema identifica que conteúdo gerará >100 slides
   - Aplica lógica de divisão inteligente nas transições entre seções

2. **Geração Múltipla**
   - Cria arquivos numerados: "_Parte1.pptx", "_Parte2.pptx", etc.
   - Apenas Parte1 recebe slide título completo
   - Partes subsequentes iniciam direto no conteúdo

3. **Abertura Coordenada**
   - Todos os arquivos abrem em sequência
   - PowerPoint gerencia múltiplas janelas

### Fluxo de Erro - Markdown Malformado

1. **Detecção de Erro**
   - Validação identifica problema estrutural
   - Erro específico exibido na própria interface (não popup)

2. **Feedback e Correção**
   - Mensagem clara sobre problema encontrado
   - Sugestão de correção no LLM source
   - Usuário corrige e cola novamente

## Componentes UI/UX e Interações

### Layout da Janela Principal

```
┌─────────────────────────────────────────────────────────┐
│ MD to PowerPoint Generator                              │
├─────────────────────────────────────────────────────────┤
│ Público: [Público Médico        ▼]                     │
│                                                         │
│ ┌─────────────────────────────────────────────────────┐ │
│ │ Cole aqui o conteúdo Markdown...                    │ │
│ │                                                     │ │
│ │                                                     │ │
│ │                                                     │ │
│ │                                                     │ │
│ │                                                     │ │
│ │                                                     │ │
│ │                                                     │ │
│ │                                                     │ │
│ └─────────────────────────────────────────────────────┘ │
│                                                         │
│ [Validar MD]              [Gerar Apresentação]         │
│                                                         │
│ Status: Aguardando conteúdo...                          │
│ ████████████████████░░░░░ 80% - Slide 45 de 56         │
└─────────────────────────────────────────────────────────┘
```

### Componentes Específicos

**Dropdown de Público**
- Posições: "Público Médico" (padrão), "Público Leigo"
- Comportamento: Seleção única, visual padrão do sistema
- Impacto: Determina template visual da apresentação

**Área de Texto**
- Funcionalidade: Somente copy/paste, sem edição
- Validação: Automática após paste
- Feedback: Mudança sutil de cor de borda (verde=válido, vermelho=erro)

**Botões de Ação**
- "Validar MD": Força re-validação manual se necessário
- "Gerar Apresentação": Botão primário, desabilitado se MD inválido

**Barra de Status e Progresso**
- Modo inativo: "Aguardando conteúdo..."
- Modo validação: "Validando estrutura..."
- Modo processamento: "Processando slide X de Y"
- Modo finalização: "Arquivos salvos em [caminho]"

## Modelos de Dados e Relacionamentos

### Entrada de Dados
```
interface MarkdownInput {
  conteudo: string
  tipoPublico: 'medico' | 'leigo'
  timestampInput: DateTime
}
```

### Estado da Interface
```
interface InterfaceState {
  statusValidacao: 'pendente' | 'valido' | 'erro'
  errosDetectados: string[]
  estimativaSlides: number
  ultimaLocalizacao: string
  processandoGeracao: boolean
  progressoAtual: number
  totalSlides: number
}
```

### Configurações Persistentes
```
interface ConfigInterface {
  tipoPublicoPadrao: 'medico' | 'leigo'
  ultimaLocalizacaoSalvamento: string
  historicoTamanhoJanela: WindowDimensions
}
```

## Requisitos de API/Serviços

### Serviços Internos Necessários

**ValidadorMarkdown**
- Input: string markdown
- Output: ValidationResult {isValid, errors[], estimatedSlides}
- Dependência: Integração com F2 (Parser)

**GeradorTimestamp**
- Input: void
- Output: string formatado "YYYYMMDD_HHMMSS"
- Padrão: "MedFunc_20250905_143022"

**GerenciadorArquivos**
- Métodos: salvarArquivo(), abrirArquivo(), lembrarLocalizacao()
- Dependência: Integração com F4 (Geração PPTX)

**DivisorInteligente**
- Input: estrutura de slides, limite por arquivo
- Output: array de grupos de slides com pontos de corte otimizados
- Lógica: Prefer cortes entre seções principais

## Considerações Técnicas

### Stack Tecnológico Alinhado
- **Framework Interface**: CustomTkinter para design moderno
- **Validação**: Integração com parser Marko da F2
- **Persistência**: Arquivo JSON local para configurações
- **Threading**: Processamento em background para UI responsiva

### Arquitetura de Componentes
```
InterfaceController
├── DropdownController (público-alvo)
├── TextAreaController (entrada MD)
├── ValidationController (conexão F2)
├── ProgressController (feedback visual)
└── FileController (conexão F4)
```

### Performance e Responsividade
- Validação assíncrona em background
- Barra de progresso com updates a cada 5 slides processados
- Timeout de 30 segundos para operações de arquivo
- Interface nunca trava durante processamento

## Casos Extremos e Tratamento de Erros

### Cenários de Erro Identificados

**MD Malformado**
- Detecção: Headers sem estrutura mínima obrigatória
- Ação: Exibir erro específico na interface
- Recuperação: Usuário corrige fonte LLM

**Conteúdo Excessivamente Grande (>500 slides)**
- Detecção: Contador na validação
- Ação: Aviso de confirmação antes de processar
- Recuperação: Usuário divide conteúdo ou confirma processamento

**Falha na Abertura de Arquivos**
- Detecção: PowerPoint não disponível/instalado
- Ação: Mostrar caminho dos arquivos gerados
- Recuperação: Usuário abre manualmente

**Problemas de Permissão de Pasta**
- Detecção: Erro ao salvar arquivo
- Ação: Prompt para escolher nova localização
- Recuperação: Lembrar nova localização como padrão

### Estratégias de Validação

**Validação de Estrutura Mínima**
```
Verificações obrigatórias:
- Pelo menos 1 header contendo "introdução"
- Pelo menos 1 header contendo "desenvolvimento"
- Pelo menos 1 header contendo "conclus"
- Pelo menos 1 header contendo "referência"
```

**Validação de Formato**
```
Verificações de consistência:
- Headers iniciados com ## ou ###
- Bullets consistentes com hífen (-)
- Placeholders de imagem bem formados ![desc]
```

## Dependências com Outras Funcionalidades

### F2 - Parser Markdown Básico
- **Dependência Crítica**: Interface chama validação do parser
- **Dados Transferidos**: String markdown raw
- **Retorno Esperado**: Estrutura validada + contagem de slides

### F3 - Templates Diferenciados
- **Dependência Funcional**: Dropdown determina template
- **Dados Transferidos**: Tipo de público selecionado
- **Retorno Esperado**: Configuração de template aplicada

### F4 - Geração PPTX
- **Dependência Crítica**: Interface triggera e monitora geração
- **Dados Transferidos**: MD validado + configurações + localização
- **Retorno Esperado**: Array de caminhos de arquivos gerados

## Considerações de Implementação

### Ordem de Desenvolvimento
1. **Layout Básico**: CustomTkinter com componentes estáticos
2. **Lógica de Estado**: Controllers e gerenciamento de estado
3. **Integração F2**: Conexão com validador MD
4. **Feedback Visual**: Barra de progresso e status
5. **Integração F4**: Geração e abertura de arquivos
6. **Polish Final**: Refinamentos de UX e tratamento de erros

### Decisões de Design
- **Responsividade**: Interface fixa, otimizada para workflow específico
- **Persistência**: Configurações mínimas em JSON local
- **Extensibilidade**: Design permite adição futura de configurações
- **Acessibilidade**: Contraste adequado, fontes legíveis

### Limitações Conhecidas
- Interface desktop apenas (sem versão mobile)
- Dependente de PowerPoint instalado para abertura automática
- Sem preview de slides (confiança no resultado do LLM)
- Sem histórico de apresentações geradas

## Abordagem de Testes

### Testes de Interface
- **Responsividade**: Teste com diferentes tamanhos de conteúdo MD
- **Estados de Erro**: Validação com MD malformado intencionalmente
- **Fluxo Completo**: Geração end-to-end com conteúdo real

### Testes de Integração
- **F2 Integration**: Validação com parser MD real
- **F4 Integration**: Geração de arquivos PPTX funcionais
- **Sistema**: Abertura automática de múltiplos arquivos

### Cenários de Teste Específicos
1. **Apresentação Pequena**: 15 slides, público médico
2. **Apresentação Grande**: 250 slides, divisão automática
3. **MD Malformado**: Headers inconsistentes, estrutura incompleta
4. **Múltiplas Gerações**: Limpeza e reuso da interface
5. **Persistência**: Lembrança de configurações entre sessões

### Critérios de Aceitação
- Geração completa em <30 segundos para apresentações <100 slides
- Zero travamentos de interface durante processamento
- Abertura automática de 100% dos arquivos gerados com PowerPoint instalado
- Detecção de 100% dos casos de MD malformado definidos
- Persistência correta de localização entre sessões