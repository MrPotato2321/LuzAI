Deploy no Railway — passo a passo

Resumo

Este projeto é um app Flask que gera treinos personalizados e PDFs. Para deixar público (acessível por celular em outra rede) recomendamos hospedar em um serviço como Railway. O backend serve também os HTML estáticos (`PagInicial.html`, `treino.html`) e a pasta `fotos/`.

Arquivos importantes

- `app.py` — servidor Flask (rotas: `/`, `/treino.html`, `/gerar-treino`, `/gerar-pdf`, `/download-pdf/<nome>`)
- `treino.html`, `PagInicial.html` — frontend
- `fotos/` — ícone/imagens
- `generated/` — pasta onde PDFs gerados são salvos (efêmera no Railway)
- `requirements.txt` — dependências
- `Procfile` — comando de inicialização para Railway

Passos para publicar no Railway (resumido)

1) Crie um repositório Git (GitHub, GitLab, etc.) e envie todo o conteúdo do projeto.
   - Exemplo básico:
     git init
     git add .
     git commit -m "Inicial commit"
     git branch -M main
     git remote add origin <url-do-repo>
     git push -u origin main

2) Crie uma conta no Railway.app e faça login.

3) No dashboard do Railway, clique em "New Project" → "Deploy from GitHub" (conecte sua conta GitHub se necessário).
   - Escolha o repositório com seu projeto.

4) Configurações importantes no Railway
   - Build: Railway detecta o projeto Python por `requirements.txt`.
   - Start/Run: Railway usa o `Procfile`. Se necessário, defina o comando de start como: `gunicorn app:app`.
   - Variables/Environment: normalmente não são necessárias variáveis extras para este app. O Railway fornece `PORT` automaticamente.

5) Deploy
   - Inicie o deploy. O Railway instalará dependências e rodará `gunicorn app:app` (via Procfile).
   - Quando o deploy finalizar você terá uma URL pública (ex: https://nome-do-projeto.up.railway.app).

6) Teste
   - Acesse a URL pública e abra `/treino.html` (ex: https://nome.up.railway.app/treino.html).
   - Preencha o formulário e gere o PDF. Observe que a pasta `generated/` é efêmera — arquivos podem desaparecer entre deploys.

Notas e recomendações

- Arquivos gerados são temporários no filesystem do Railway. Para persistência e downloads permanentes, use um serviço de armazenamento (S3, Backblaze B2, ou similar) e salve o PDF lá, retornando a URL ao usuário.

- ReportLab (usado para gerar PDFs) funciona em Railway (é pacote Python puro), mas verifique logs se houver erro de fonte/fontes.

- Segurança: não exponha o backend em produção sem HTTPS e sem validações adequadas dos dados. Railway fornece HTTPS por padrão.

- Se quiser, posso gerar um passo-a-passo detalhado com prints/capturas de tela que mostra o fluxo exato no Railway (conexão ao GitHub, deploy, logs).

Com isso preparado, avise qual etapa você quer que eu faça agora (ex: criar o repositório Git, ajustar `app.py` para salvar nome de arquivo sem caracteres inválidos, ou gerar instruções detalhadas com capturas).