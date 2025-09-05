# Masterplan: MD to PowerPoint Generator

## Visão Geral

Aplicativo em Python para converter textos em Markdown para apresentações PowerPoint de forma rápida e prática. Focado no uso pessoal do Dr. Alain Dutra para criação eficiente de palestras em congressos e materiais educativos para pacientes.

## Público-Alvo

Usuário único: Dr. Alain Dutra
- Médico urologista especialista em medicina funcional
- Cria apresentações para congressos médicos e educação de pacientes
- Trabalha naturalmente com Markdown
- Prioriza praticidade e velocidade sobre complexidade

## Funcionalidades Essenciais (Versão 1)

### F1: Interface Simples
- Janela única com área de texto para colar conteúdo MD
- Botões de seleção: "Congresso" ou "Educação Paciente"
- Botão "Gerar Apresentação"
- Feedback visual simples (barra de progresso/status)

### F2: Parser Markdown Básico
- Reconhecimento de headers (##, ###)
- Processamento de bullets com hífen (-)
- Detecção básica de placeholders de imagem ![descrição]
- Quebra automática de seções em slides

### F3: Templates Diferenciados
- Template "Congresso": Design profissional, cores sóbrias
- Template "Educação Paciente": Design amigável, cores acolhedoras
- Ambos incluem slide título automático: "Dr. Alain Dutra - Urologia / Medicina Funcional"

### F4: Geração PPTX
- Criação automática de slides baseada no script existente
- Placeholders simples para imagens (caixas vazias com texto indicativo)
- Formatação consistente e limpa
- Salvamento com timestamp no nome do arquivo

## Abordagem Técnica

### Tech Stack
- Python 3.8+
- python-pptx (biblioteca já dominada)
- tkinter (interface gráfica nativa)
- markdown (parser MD)

### Arquitetura Simples
- Interface: tkinter com layout minimalista
- Parser: módulo dedicado para processar MD
- Templates: classes simples com configurações pré-definidas
- Generator: evolução do script atual

### Estrutura de Dados
- Entrada: string Markdown
- Processamento: lista de seções com título e conteúdo
- Saída: arquivo PPTX na pasta local

## Requisitos de Dados

### Entrada
- Texto em formato Markdown
- Seleção manual do tipo de apresentação

### Processamento
- Headers como títulos de slides
- Bullets como pontos de conteúdo
- Placeholders de imagem como caixas vazias

### Saída
- Arquivo PPTX com nome timestamped
- Localização: mesma pasta do executável

## Experiência do Usuário

### Fluxo Principal
1. Usuário abre aplicativo
2. Seleciona tipo: "Congresso" ou "Educação Paciente"
3. Cola texto Markdown na área de texto
4. Clica "Gerar Apresentação"
5. Aplicativo processa e salva PPTX
6. Feedback de conclusão com caminho do arquivo

### Interface Minimalista
- Uma janela, sem menus complexos
- Controles essenciais visíveis
- Feedback claro de status
- Tempo de processamento: poucos segundos

## Fases de Desenvolvimento

### Fase 1: Core MVP (Prioridade Alta)
- Interface básica tkinter
- Parser MD fundamental
- Um template simples universal
- Geração PPTX básica

### Fase 2: Templates e Polish (Prioridade Média)
- Implementar dois templates distintos
- Slide título automático
- Refinamento de formatação
- Tratamento de erros básico

### Fase 3: Melhorias de UX (Prioridade Baixa)
- Preview de slides (opcional)
- Configurações básicas (tamanho fonte, etc.)
- Validação de entrada MD

## Funcionalidades Futuras (Não Prioritárias)

### Features Avançadas para Versões Posteriores
- Integração PubMed (@pmid:12345678)
- Export para PDF
- Biblioteca de ícones médicos
- Templates específicos (Caso Clínico, Revisão, etc.)
- Executável standalone (PyInstaller)
- Cache offline para referências
- Inserção automática de imagens reais

### Integrações Futuras
- Busca automática de referências Vancouver
- Sincronização com bibliotecas médicas
- Templates personalizáveis via configuração

## Desafios Potenciais e Soluções

### Desafio 1: Parsing MD Inconsistente
**Solução**: Validação básica de entrada e formatação padrão esperada

### Desafio 2: Templates Rígidos
**Solução**: Configuração simples via constantes no código

### Desafio 3: Tamanho de Imagens
**Solução**: Placeholders fixos com dimensões padrão

### Desafio 4: Performance com Textos Longos
**Solução**: Limitação natural da biblioteca python-pptx já testada

## Critérios de Sucesso

### Objetivos Mensuráveis
- Redução de 80% no tempo de criação de apresentações
- Interface utilizável sem treinamento
- Geração consistente de slides formatados
- Zero dependências externas na versão final

### Indicadores de Qualidade
- Apresentações geradas prontas para uso imediato
- Formatação profissional consistente
- Processo intuitivo e rápido
- Estabilidade na geração de arquivos

## Próximos Passos

### Decisão Arquitetural
1. **Escolha da Stack Inicial**: Desktop (CustomTkinter) vs Web (Streamlit)
2. **Validação do Masterplan**: Revisão e ajustes técnicos com Dr. Alain
3. **Prototipagem Rápida**: Teste das bibliotecas principais (CustomTkinter + Marko)

### Implementação MVP
1. **Setup do Ambiente**: 
   - Python 3.8+ virtual environment
   - `pip install customtkinter marko python-pptx`
2. **Desenvolvimento Fase 1**: Interface + Parser + Generator básicos
3. **Testes Iterativos**: Validação com conteúdo real do Dr. Alain
4. **Refinamento**: Ajustes baseados no feedback de uso

### Roadmap Técnico
1. **Semana 1-2**: MVP Desktop funcional
2. **Semana 3**: Polish e templates diferenciados
3. **Semana 4**: Testes e otimizações
4. **Futuro**: Avaliação para migração web (Streamlit)

**Estimativas Atualizadas**:
- **MVP Desktop**: 2-3 semanas
- **Versão Completa Desktop**: 4-5 semanas  
- **Migração Web (se necessário)**: +3-4 semanas

**Complexidade**: Baixa a Média (bibliotecas modernas facilitam desenvolvimento)