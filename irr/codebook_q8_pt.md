# Code book: Questões abertas Q8.1-Q8.5 (estudo Gandalf)

Code book da análise temática das cinco questões abertas do questionário (N=17 respondentes). Codificação multilabel: cada resposta pode receber de 0 a 3 códigos **da própria questão**. Lista vazia é válida e significa que a resposta não se encaixa em nenhum código da questão (ex.: respondente que declara não ter percebido limitação). Não criar códigos novos: divergências de cobertura devem ser registradas como observação, não como código ad hoc.

## Q8.1: "Quais foram os principais benefícios percebidos no uso do Gandalf?"

| Código | Definição (aplicar quando a resposta menciona...) |
|---|---|
| `unseen-issue-detection` | Detecção de problemas, erros ou inconsistências que passariam despercebidos pela revisão humana (desatenção, fadiga, volume). |
| `code-standardization` | Padronização do código: aderência a convenções do projeto, consistência de estilo, redução de código repetido/incentivo a reuso. |
| `support-large-prs` | Ajuda especificamente em PRs grandes ou com muitos arquivos/linhas. |
| `cycle-acceleration` | Aceleração do ciclo de revisão ou do fluxo de entrega (revisões mais rápidas, menos espera). |
| `team-collaboration-support` | Apoio à colaboração, comunicação ou aprendizado entre membros da equipe. |
| `best-practice-reinforcement` | Reforço de boas práticas de engenharia (Clean Code, SOLID, segurança etc.) como benefício percebido. |
| `naming-quality` | Melhoria de nomes (variáveis, funções) e clareza de nomenclatura. |

## Q8.2: "Quais limitações ou problemas você observou?"

| Código | Definição |
|---|---|
| `context-blindness` | Falta de contexto além do diff: o agente não vê o repositório, a tarefa, o histórico ou o entorno da mudança; sugestões que extrapolam o trecho alterado. |
| `false-positives` | Apontamentos incorretos ou irrelevantes tratados como problema (alarmes falsos). |
| `no-cross-pr-learning` | Ausência de memória entre PRs: o agente repete observações, não aprende com feedback anterior. |
| `unaware-of-utilities` | Desconhecimento de utilitários, pacotes ou camadas internas do projeto (ex.: funções "utils" globais). |
| `over-rigidity` | Rigidez excessiva: aplicação inflexível de regras genéricas, sem tolerância ao que o time considera adequado. |
| `business-rules-blindness` | Desconhecimento das regras de negócio do sistema. |
| `architectural-blindness` | Desconhecimento da arquitetura do projeto (camadas, decisões estruturais). |

## Q8.3: "Em que situações você não confiaria no Gandalf para revisão de código?"

| Código | Definição |
|---|---|
| `business-critical` | Sistemas ou mudanças críticas para o negócio (impacto financeiro/operacional direto). |
| `complex-business-logic` | Lógica de negócio complexa, fluxos com muitas dependências de domínio. |
| `legacy-tribal-knowledge` | Código legado ou dependente de conhecimento tácito/tribal da equipe. |
| `security-sensitive` | Mudanças sensíveis à segurança. |
| `architectural-decisions` | Decisões arquiteturais ou mudanças estruturais do sistema. |

## Q8.4: "Que melhorias seriam necessárias para tornar o Gandalf mais útil em contextos industriais?"

| Código | Definição |
|---|---|
| `repo-wide-context` | Acesso a contexto além do diff: repositório completo, descrição do PR/tarefa, documentação, camadas do projeto. |
| `learning-from-history` | Aprendizado com o histórico: memória entre PRs, evolução com feedback acumulado. |
| `severity-tiers` | Classificação das sugestões por severidade/prioridade. |
| `language-domain-config` | Especialização por linguagem, domínio ou projeto (configuração/calibração específica). |
| `human-feedback-loop` | Mecanismo de feedback do usuário para o agente (aceitar/rejeitar/sinalizar sugestões, relatórios). |

## Q8.5: "Você utilizaria o Gandalf em projetos críticos? Por quê?"

| Código | Definição |
|---|---|
| `would-use-with-double-review` | Usaria, desde que com revisão humana obrigatória/dupla checagem. |
| `would-not-use` | Não usaria em projetos críticos. |
| `would-use-as-first-pass` | Usaria como primeira passada/filtro antes da revisão humana. |
| `conditional-on-improvements` | Usaria somente se melhorias específicas fossem implementadas. |

## Procedimento de codificação

1. Ler a resposta original (PT) da questão.
2. Atribuir de 0 a 3 códigos da lista da questão correspondente.
3. Registrar o resultado como `respondent_id,question,codes` (códigos separados por `;`).
4. Dúvidas ou casos-limite: registrar observação livre por célula, sem criar código novo.
