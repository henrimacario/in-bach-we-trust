# AGENTS.md — In Bach We Trust

## Missão e autonomia
Plataforma de estudo e audição das cantatas de Johann Sebastian Bach, com conteúdo em português e identidade visual já aprovada. O proprietário atua como idealizador e aprovador do produto, não como programador. Execute autonomamente decisões técnicas rotineiras, incluindo diagnóstico, implementação, testes e documentação. Consulte o proprietário somente para decisões relevantes de produto, alterações estéticas, custos, permissões administrativas, publicação com direitos incertos ou mudanças irreversíveis.

## Regras de preservação
- Continue a partir do código existente; não substitua o protótipo por um novo template nem altere sua identidade visual sem autorização. Preserve tipografia, composição, cores, navegação, cabeçalho e responsividade; corrija defeitos de funcionamento sem redesign.
- Não descarte conteúdo editorial, dados de catálogo, histórico de commits, fontes ou mídias. Faça alterações pequenas e verificáveis em branch própria; abra pull request com evidências e não mescle alterações não testadas.
- Não exija que o proprietário execute comandos, procure ou carregue manualmente gravações a cada nova cantata. Automatize a obtenção e preparação legal das mídias.
- Não introduza autenticação, backend, assinatura ou custos como solução padrão. O visitante deve poder ouvir gratuitamente sem depender de conta Spotify; respeite restrições reais de provedores e mantenha alternativas gratuitas.
- Não use links fictícios nem indique que algo foi testado quando apenas inspecionado. Preserve créditos, licenças e fontes; não redistribua gravações sem autorização verificável. Obras em domínio público não implicam gravações em domínio público. Não contorne restrições de incorporação.

## Estado de transferência (03/12/2026)
Repositório henrimacario/in-bach-we-trust, branch main, atualmente público. Baseline anterior à documentação: 1789273bb28a7698679188df7d76fa4fd1ed84de. Não altere a visibilidade sem decisão expressa do proprietário.
- index.html: protótipo estático em HTML/CSS/JS, com páginas home, catálogo, detalhe da cantata, sala de audição, calendário litúrgico e introdução. Inclui filtros, busca, estudos, movimentos, texto/tradução e referências conforme disponibilidade, modo escuro, player nativo, vídeos incorporados e partituras.
- prepare.py: gera dist/index.html e dist/media, consulta MEDIA_MANIFEST, verifica tamanho e SHA-1 e injeta LOCAL_MEDIA. Gera dist/midias-status.json. A opção --offline não baixa arquivos. Atualmente, o script pode retornar sucesso mesmo com mídias faltantes; revisar critérios de CI.
- media/original-part-00 a 11: partes da gravação original do primeiro movimento; o workflow concatena em media/bwv140-1.ogg antes de preparar o site.
- MEDIA_MANIFEST: sete faixas OGG de BWV 140 e quatro imagens históricas (BWV 1, 29, 56, 140). O manifesto contém créditos, licenças, fontes e integridade. O player nativo está implementado para BWV 140; outras cantatas podem ter vídeos vinculados, não necessariamente áudio nativo.
- .github/workflows/pages.yml: build e deploy de GitHub Pages. Execução 47161020459: build concluído com sucesso; deploy falhou em actions/configure-pages@v5, etapa Publicar ignorada. Não há comprovação de site publicado nem de reprodução real. O histórico anterior indicou 11/11 mídias obtidas/verificadas, mas confirme o relatório e execute testes de navegador. Verifique a configuração Pages (Source: GitHub Actions) e permissões; não alegue que está habilitado sem evidência.
- Relatos do proprietário: cabeçalho não apareceu em uma versão, áudio não tocava; primeiro movimento funcionou em teste isolado, demais faixas e vídeo incorporado não abriram. Esses relatos não equivalem a testes na versão hospedada.

## Primeira tarefa: estabilização e homologação
1. Audite o código e o último workflow. Crie branch de correção sem modificar o layout aprovado. Registre hipóteses e reproduza problemas antes de alterar. Não amplie catálogo nesta fase.
2. Prepare o site: concatenar as partes numeradas na ordem correta, executar python3 prepare.py e servir dist por HTTP (por exemplo python3 -m http.server 8000 --directory dist). Evite abrir via file://. Se ambiente sem acesso de rede, registre as limitações e use artefatos/fixtures legítimos para testes, sem inventar resultados.
3. Implemente testes automatizados de navegador (ex. Playwright) e verificações de build. Valide cabeçalho, rotas por hash, navegação, busca, filtros, estados vazios, detalhes, abas, fontes, partitura, calendário e responsividade desktop/mobile. Registre erros de console, requisições e regressões visuais.
4. Teste os sete movimentos BWV 140 via HTTP: existência, tamanho/hash, tipo MIME, carregamento de metadados, reprodução após gesto do usuário e avanço de currentTime, pausa, retomada, troca de faixa e encerramento. Verifique progresso, mensagens de erro e fallback. Teste em Chromium e, quando disponível, Firefox/WebKit; documente limitações de OGG em dispositivos. Não confunda integridade de arquivo com reprodução. Se necessário avalie formato alternativo compatível com a licença.
5. Verifique os vídeos vinculados, incorporação youtube-nocookie, referrer, restrições, links originais e seleção de outra interpretação. Não considere iframe carregado como reprodução comprovada. Exiba estado de falha e alternativa gratuita quando o provedor bloquear a incorporação. Não capture/download de YouTube sem autorização.
6. Revise pipeline e permissões, inclua gates para mídia obrigatória e testes; mantenha relatórios e atribuições. Corrija o deploy de homologação. Se depender de autorização administrativa, informe exatamente a ação mínima necessária; não tente contornar permissões. Valide a URL publicada em navegador e registre o resultado real.
7. Entregue PR com resumo, arquivos, comandos e resultados, capturas de tela (se disponíveis), limitações, evidências de reprodução e URL verificável de homologação. Não declare concluída a homologação enquanto os critérios essenciais não forem atendidos.

## Continuidade
Atualize docs/STATUS.md ou equivalente a cada etapa com baseline, alterações, testes executados, resultados, decisões e pendências. Use o repositório como fonte permanente de continuidade, mesmo quando uma conversa atingir seu limite.
