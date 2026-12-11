# Candidato consolidado — In Bach We Trust

## Baseline validada
Commit c2b189881ad64e4d427c432549034f334ec8160a; fluxo 48793667253, job 150013044931.
Sete fluxos aprovados; 207 fichas principais e duas complementares (1.430 movimentos), 12 mídias verificadas, oito movimentos com reprodução nativa real. O teste Chromium validou navegação, busca, layout responsivo e persistência. O deploy foi ignorado, conforme esperado para a branch de revisão. Não equivale à validação de todos os vídeos externos nem a revisão filológica independente.

## Entrega
O workflow gera, após testes bem-sucedidos, um artefato `in-bach-we-trust-candidato` contendo o ZIP do diretório estático já compilado e um manifesto SHA-256. O arquivo principal está na raiz do ZIP. Preserva créditos, fontes, licenças e mídias verificadas. O artefato tem retenção de 30 dias e pertence ao repositório público: **não é um canal privado de distribuição**.

## Hospedagem
O site anterior está em GitHub Pages público; a branch de revisão não deve ser mesclada automaticamente. Para hospedagem restrita, utilizar ambiente com autenticação e autorização no servidor para todos os arquivos, inclusive áudio, imagens e JSON, com HTTPS. Não usar senha JavaScript, URL não divulgada ou robots.txt como proteção. GitHub Pages privado exige organização com Enterprise Cloud (https://docs.github.com/en/enterprise-cloud@latest/pages/getting-started-with-github-pages/about-privately-published-github-pages-sites). Não foram contratados serviços, criadas contas nem alterada a visibilidade.

## Gate de aceitação
- Confirmar a geração do pacote e SHA-256 do ZIP.
- No destino autorizado, validar autenticação, negação de acesso anônimo aos arquivos e reprodução dos áudios locais após login.
- Verificar navegação em desktop e celular reais; testes responsivos em Chromium não são testes em todos os dispositivos.
- Informar a limitação persistente do YouTube (erro 150 inclusive no controle); alternativas institucionais e links externos sem certificação integral.
- Preservar o aviso de traduções preliminares; revisão independente pendente.
- Entregar URL apenas após verificação de acesso efetivamente restrito. Não substituir a versão pública sem autorização.

## Lote 107 — separação dos fluxos
A comparação entre main e editorial identificou seis commits exclusivos de main, todos no workflow pages.yml. O merge de main **na branch editorial** preserva seu workflow público exatamente como está e mantém os 207+2 estudos. O novo `candidate.yml` é acionado por push na branch editorial; realiza os testes e empacota o build, sem job de deploy. Não mesclar a PR #30 para main: a rotina pública existente foi desenhada para uma raiz estável e beta antiga e precisa de uma decisão explícita antes de qualquer futura alteração de publicação. O pacote não é privado. As quatro novas verificações de empacotamento ainda precisam de execução. Lote 106 não tinha execução encontrada para seu SHA; não atribuir aprovação a ele.
