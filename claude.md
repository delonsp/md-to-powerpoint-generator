# MD to PowerPoint Generator

## Visão Geral

Aplicativo desktop em Python para converter textos em Markdown para apresentações PowerPoint profissionais. Desenvolvido especificamente para Dr. Alain Dutra (médico urologista e especialista em medicina funcional) para criação eficiente de palestras médicas e materiais educativos.

## Funcionalidades Principais

- **Interface Simples**: Janela única com área de texto para Markdown e seleção de público-alvo
- **Parser Inteligente**: Processamento MD com análise semântica via Google Gemini 2.5 Flash
- **Templates Diferenciados**: Design profissional para público médico e amigável para público leigo
- **Geração PPTX**: Criação automática com divisão inteligente para apresentações grandes

## Stack Tecnológico

- **Python 3.8+**
- **CustomTkinter**: Interface gráfica moderna
- **Marko**: Parser Markdown robusto
- **python-pptx**: Geração de arquivos PowerPoint
- **Google Generative AI**: Análise semântica e otimização de slides

## Estrutura do Projeto

```
generate_slides_pptx/
├── src/
│   ├── interface/          # F1 - Interface Simples
│   ├── parser/            # F2 - Parser Markdown
│   ├── templates/         # F3 - Templates Diferenciados  
│   └── generator/         # F4 - Geração PPTX
├── config/
│   ├── templates.json     # Configurações visuais
│   └── settings.json      # Configurações gerais
├── docs/                  # Documentação técnica
└── tests/                 # Testes automatizados
```

## Comandos de Desenvolvimento

### Configuração Inicial
```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

# Instalar dependências
pip install -r requirements.txt
```

### Execução
```bash
# Executar aplicativo
python src/main.py

# Modo debug
python src/main.py --debug

# Testes
pytest tests/
```

### Build e Deploy
```bash
# Gerar executável standalone
pyinstaller --onefile --windowed src/main.py

# Executável otimizado
pyinstaller --onefile --windowed --add-data "config;config" src/main.py
```

## Fluxo de Uso

1. **Seleção de Público**: Escolher "Público Médico" ou "Público Leigo"
2. **Input de Conteúdo**: Colar texto Markdown na área de texto
3. **Validação**: Sistema verifica estrutura e estima número de slides
4. **Geração**: Processo automático com barra de progresso
5. **Resultado**: Arquivos PPTX salvos com timestamp e abertura automática

## Templates

### Público Médico
- **Cores**: Azul escuro (#1f3a5f), Cinza profissional (#2c3e50)
- **Fonte**: Calibri Light/Regular
- **Estilo**: Design limpo, formal, científico

### Público Leigo  
- **Cores**: Verde suave (#27ae60), Azul claro (#3498db)
- **Fonte**: Segoe UI
- **Estilo**: Design amigável, acessível, acolhedor

## Divisão Automática

Para apresentações >100 slides:
- Divisão inteligente respeitando fim de seções
- Múltiplos arquivos numerados sequencialmente
- Slide "Referências" sempre na última parte
- Abertura simultânea de todos os arquivos

## Configuração de API

Configurar Google Gemini API no arquivo `config/settings.json`:

```json
{
  "gemini": {
    "apiKey": "sua_api_key_aqui",
    "timeout": 60000,
    "maxRetries": 3
  }
}
```

## Estrutura de Slides Esperada

O Markdown deve conter pelo menos:
- Header "Introdução" (##)
- Header "Desenvolvimento" (##) 
- Header "Conclusões" (##)
- Header "Referências" (##)

### Exemplo de Formato
```markdown
## Introdução
- Tópico principal
- Contexto relevante

## Desenvolvimento
### Subtópico 1
- Ponto importante
- Evidência científica

![Placeholder para imagem]

---

### Subtópico 2
- Outro ponto
- Dados clínicos

## Conclusões
- Resumo dos achados
- Implicações práticas

## Referências
1. Autor et al. Título. Journal 2023.
```

## Tratamento de Erros

- **Fallback automático**: Se API Gemini falhar, usa parser básico
- **Salvamento parcial**: Preserva progresso em caso de falha
- **Validação rigorosa**: Verifica estrutura MD antes de processar
- **Logs detalhados**: Para debugging e suporte

## Performance

- **Processamento**: <3 minutos para 200 slides
- **Memória**: Otimizada para apresentações de até 500 slides  
- **Cache inteligente**: Reutiliza análises LLM por 24h
- **Threading**: Interface não trava durante processamento

## Limitações Conhecidas

- Requer PowerPoint instalado para abertura automática
- Dependente de conectividade para análise LLM avançada
- Fontes podem variar entre sistemas
- Máximo recomendado: 500 slides por apresentação

## Logs e Debug

```bash
# Logs detalhados
tail -f logs/presentation_generator.log

# Debug específico
python src/main.py --debug --verbose
```

## Suporte e Manutenção

- Configurações em `config/settings.json`
- Templates customizáveis em `config/templates.json`  
- Logs salvos em `logs/`
- Backup automático de configurações