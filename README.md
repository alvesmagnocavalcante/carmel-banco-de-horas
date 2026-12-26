# Carmel – Meu Banco de Horas

Protótipo demonstrativo de consulta ao banco de horas para colaboradores da Carmel Hotéis. O login usa usuário e senha fictícios para mostrar o fluxo de acesso. Os registros são de demonstração e **não há conexão com o RHID**.

## Executar localmente

Requer Python 3.12 ou superior e `uv` para criar o ambiente virtual.

```powershell
uv venv .venv --python 3.12
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Abra <http://localhost:8000>. O endpoint de saúde está em <http://localhost:8000/health>.

Na tela de acesso, clique em um dos quatro perfis demonstrativos para preencher usuário e senha e depois clique em **Entrar no meu painel**. A senha fictícia comum é `Carmel@2026`. No desktop, o botão ao lado do logotipo na barra lateral recolhe a navegação; no celular, o menu abre pelo botão no canto superior esquerdo.

## Executar com Docker

Com o Docker Desktop em execução, na pasta do projeto:

```powershell
docker build -t carmel-banco-horas .
docker run --rm -p 8080:8000 -e SESSION_SECRET="troque-esta-chave-para-a-demo" carmel-banco-horas
```

Abra <http://localhost:8080>. O endpoint de saúde está em <http://localhost:8080/health>. Para parar, pressione `Ctrl+C` no terminal. O Dockerfile inclui um healthcheck e não requer Docker Compose nem Node.js. Para publicar em um servidor, configure uma chave `SESSION_SECRET` própria. Os perfis e senhas deste demo continuam fictícios e visíveis a quem acessar a aplicação.

Com o servidor em execução, rode os testes de fluxo e consistência:

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Estrutura

- `app/main.py`: rotas FastAPI, sessão demonstrativa e fragmentos HTMX.
- `app/service.py`: camada de leitura dos dados, cálculos em minutos inteiros e filtros.
- `data/employees.json`: quatro cenários fictícios. As datas são relativas ao dia atual para que os filtros continuem úteis.
- `app/templates` e `app/static`: interface Jinja2, Tailwind CSS, HTMX, Chart.js, Lucide, fonte Roboto e recursos da identidade visual, todos servidos localmente.

As bibliotecas de frontend são arquivos estáticos versionados no projeto. O demo não precisa de Node.js nem acesso a CDN. O modo escuro pode ser alternado no acesso e no painel; a escolha fica salva no navegador.

A interface usa a paleta institucional da rede Carmel: marrom `#4C3427`, neutros `#9F9385`, `#DBD4CA` e `#E8E7E1`, areia `#E7D0A7`, preto `#1D1D1B` e terracota `#B14D1D`.

O saldo acumulado é a soma de todas as movimentações. O filtro de 30 ou 90 dias afeta o histórico e o resumo do período; o saldo total permanece acumulado. O gráfico inicia no saldo anterior ao período filtrado. “Simular atualização” renova o horário da consulta e recarrega a leitura dos mesmos dados fictícios; não altera qualquer registro.

Para uma integração futura, substitua `MockHoursService` por uma implementação que obtenha dados autorizados do RHID, preservando o formato retornado à interface. Este protótipo não define endpoints reais nem realiza chamadas externas.
