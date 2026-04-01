# Advanced To-Do List

Aplicação full-stack de gerenciamento de tarefas desenvolvida como projeto take-home. Backend em **Django REST Framework**, frontend em **React + Vite**, banco de dados **PostgreSQL**, autenticação via **JWT**, e tudo rodando em containers **Docker**.

Meu nome é **Érick**, tenho 21 anos e trabalho com **Python e RPA**. Neste projeto, busquei construir algo que fosse além de um CRUD simples — implementei compartilhamento de tarefas com permissões granulares, integração com API externa, testes automatizados tanto no backend quanto end-to-end, e uma interface moderna em dark mode.

---

## Sumário

- [Stack Tecnológica](#stack-tecnológica)
- [Arquitetura](#arquitetura)
- [Pré-requisitos](#pré-requisitos)
- [Como Rodar](#como-rodar)
- [Documentação da API](#documentação-da-api)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Modelos de Dados](#modelos-de-dados)
- [Sistema de Compartilhamento](#sistema-de-compartilhamento)
- [Integração com API Externa](#integração-com-api-externa)
- [Testes](#testes)
- [CI/CD](#cicd)
- [Decisões Técnicas e Justificativas](#decisões-técnicas-e-justificativas)
- [Histórico de Commits](#histórico-de-commits)

---

## Stack Tecnológica

| Camada | Tecnologia | Versão | Motivo da Escolha |
|--------|-----------|--------|-------------------|
| Backend | Django + DRF | 5.x / 3.15 | Framework Python que conheço bem; DRF acelera muito a construção de APIs REST |
| Autenticação | SimpleJWT | 5.x | Tokens JWT stateless — ideal para SPAs, sem precisar gerenciar sessão no servidor |
| Banco de Dados | PostgreSQL | 16 | Banco relacional robusto e production-ready; boa integração com Django |
| Filtragem | django-filter | 24.x | Integração declarativa com ViewSets, evita lógica manual nos querysets |
| Frontend | React | 18.x | Componentização, hooks e um ecossistema maduro para interfaces interativas |
| Bundler | Vite | 5.x | Hot Module Replacement instantâneo; muito mais rápido que CRA para desenvolvimento |
| HTTP Client | Axios | 1.x | Interceptors nativos facilitam injetar o token JWT e tratar refresh automático |
| Roteamento | React Router | 6.x | Roteamento client-side padrão do ecossistema React |
| Testes (BE) | pytest + pytest-django | 8.x / 4.x | Sintaxe mais limpa que unittest; fixtures reutilizáveis |
| Testes (E2E) | Selenium | 4.x | Automação de browser para validar o fluxo completo do usuário |
| Containers | Docker + Compose | — | Ambiente reproduzível; qualquer máquina roda o projeto sem instalar nada |
| CI/CD | GitHub Actions | — | Pipeline automatizado integrado ao GitHub |

---

## Arquitetura

```
┌─────────────────────────────────────────────────────┐
│                  Docker Compose                      │
│                                                      │
│  ┌────────────┐    REST / JWT    ┌────────────┐     │
│  │  Frontend  │ ───────────────► │  Backend   │     │
│  │  React     │                  │  Django    │     │
│  │  :5173     │                  │  :8000     │     │
│  └────────────┘                  └─────┬──────┘     │
│                                        │             │
│                                  ┌─────┴──────┐     │
│                                  │ PostgreSQL │     │
│                                  │ :5432      │     │
│                                  └────────────┘     │
└─────────────────────────────────────────────────────┘
                                        │
                                 ┌──────┴───────┐
                                 │ ZenQuotes.io │
                                 │  (externo)   │
                                 └──────────────┘
```

O frontend se comunica exclusivamente via REST API com o backend. Toda requisição autenticada envia um token JWT no header `Authorization: Bearer <token>`. O backend é o único que faz chamadas externas (ZenQuotes.io), mantendo o frontend desacoplado de dependências externas.

---

## Pré-requisitos

- **Docker** e **Docker Compose** instalados e rodando
- Portas **5432**, **8000** e **5173** livres
- **Não precisa** instalar Python, Node.js ou PostgreSQL localmente — tudo roda nos containers

---

## Como Rodar

```bash
# 1. Clone o repositório
git clone <url-do-repositório>
cd projeto-bravi

# 2. Crie o arquivo de ambiente a partir do template
cp .env.example .env          # Linux/Mac
copy .env.example .env        # Windows

# 3. Suba os containers (build + execução)
docker-compose up --build -d

# 4. Verifique se os 3 containers estão rodando
docker-compose ps

# 5. Acesse a aplicação
# Frontend: http://localhost:5173
# API:      http://localhost:8000/api/
# Admin:    http://localhost:8000/admin/

# 6. (Opcional) Criar superusuário para o painel admin
docker-compose exec backend python manage.py createsuperuser

# 7. Para parar tudo
docker-compose down

# Para parar e apagar o banco de dados
docker-compose down -v
```

---

## Documentação da API

Todas as rotas (exceto register e login) exigem autenticação via header `Authorization: Bearer <access_token>`.

### Autenticação

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `POST` | `/api/auth/register/` | Registrar novo usuário |
| `POST` | `/api/auth/login/` | Obter tokens JWT (access + refresh) |
| `POST` | `/api/auth/refresh/` | Renovar o access token |
| `GET` | `/api/auth/me/` | Dados do usuário logado |
| `GET` | `/api/auth/users/?search=` | Buscar usuários por username (para compartilhamento) |

### Categorias

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `GET` | `/api/categories/` | Listar categorias do usuário (sem paginação) |
| `POST` | `/api/categories/` | Criar categoria |
| `GET` | `/api/categories/{id}/` | Detalhe de uma categoria |
| `PUT` | `/api/categories/{id}/` | Atualizar categoria |
| `DELETE` | `/api/categories/{id}/` | Deletar categoria |

### Tarefas

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `GET` | `/api/tasks/` | Listar tarefas (com filtros, busca e paginação) |
| `GET` | `/api/tasks/stats/` | Estatísticas agregadas (total, completas, pendentes, compartilhadas) |
| `POST` | `/api/tasks/` | Criar tarefa |
| `GET` | `/api/tasks/{id}/` | Detalhe de uma tarefa |
| `PUT` | `/api/tasks/{id}/` | Atualizar tarefa |
| `PATCH` | `/api/tasks/{id}/` | Atualização parcial (ex: marcar como concluída) |
| `DELETE` | `/api/tasks/{id}/` | Deletar tarefa (somente dono) |
| `POST` | `/api/tasks/{id}/share/` | Compartilhar tarefa com outro usuário |
| `DELETE` | `/api/tasks/{id}/unshare/{uid}/` | Revogar compartilhamento |
| `GET` | `/api/tasks/{id}/shares/` | Listar compartilhamentos de uma tarefa |

**Parâmetros de query para `GET /api/tasks/`:**

| Parâmetro | Tipo | Descrição |
|-----------|------|-----------|
| `is_completed` | bool | Filtrar por status de conclusão |
| `priority` | string | `low`, `medium` ou `high` |
| `category` | int | ID da categoria |
| `search` | string | Busca por título e descrição |
| `page` | int | Página (10 resultados por página) |
| `owned_only` | bool | Retornar somente tarefas próprias |
| `shared_only` | bool | Retornar somente tarefas compartilhadas comigo |

### Integração Externa

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| `GET` | `/api/integrations/tips/` | Obter frase motivacional (ZenQuotes.io) |

---

## Estrutura do Projeto

```
projeto-bravi/
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── pytest.ini                    # Configuração do pytest
│   ├── conftest.py                   # Fixtures compartilhadas para testes
│   ├── manage.py
│   ├── config/                       # Configuração Django
│   │   ├── settings.py               # Settings completo (env-driven)
│   │   ├── urls.py                   # Roteamento raiz da API
│   │   ├── wsgi.py
│   │   └── asgi.py
│   └── apps/
│       ├── users/                    # Registro, login JWT, perfil, busca de usuários
│       │   ├── serializers.py        # RegisterSerializer, UserSerializer, UserSearchSerializer
│       │   ├── views.py              # RegisterView, MeView, UserSearchView
│       │   ├── urls.py
│       │   └── tests/                # 15 testes (registro, auth, perfil, busca)
│       ├── categories/               # CRUD de categorias
│       │   ├── models.py             # Category (name, owner, unique_together)
│       │   ├── serializers.py        # Validação de nome único por dono
│       │   ├── views.py              # CategoryViewSet (sem paginação)
│       │   └── tests/                # 9 testes
│       ├── tasks/                    # CRUD de tarefas + compartilhamento
│       │   ├── models.py             # Task + TaskShare
│       │   ├── serializers.py        # TaskSerializer (is_owner, shared_permission)
│       │   ├── views.py              # TaskViewSet (CRUD + share/unshare/stats)
│       │   ├── permissions.py        # IsTaskOwner, IsTaskOwnerOrSharedView/Edit
│       │   ├── filters.py            # TaskFilter (django-filter)
│       │   ├── pagination.py         # TaskPagination (10/página, máx 50)
│       │   └── tests/                # 30 testes (CRUD, sharing, filtros, paginação)
│       └── integrations/             # API externa
│           ├── services.py           # ProductivityTipService + fallback
│           ├── views.py              # View fina (delega ao service)
│           └── tests/                # 5 testes (mock do service e da view)
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── package-lock.json             # Lockfile para builds determinísticos
│   ├── vite.config.js
│   ├── index.html
│   ├── src/
│   │   ├── api/client.js             # Axios com interceptor JWT (refresh silencioso)
│   │   ├── context/AuthContext.jsx    # Estado de autenticação (login, register, logout)
│   │   ├── pages/
│   │   │   ├── Login.jsx             # Login com username/senha
│   │   │   ├── Register.jsx          # Cadastro com validação
│   │   │   ├── Dashboard.jsx         # Estatísticas + frase motivacional
│   │   │   ├── TaskList.jsx          # CRUD de tarefas com filtros e paginação
│   │   │   ├── Categories.jsx        # Grid de categorias com CRUD inline
│   │   │   └── SharedTasks.jsx       # Tarefas compartilhadas comigo (view/edit)
│   │   ├── components/
│   │   │   ├── Navbar.jsx            # Navegação com estado ativo
│   │   │   ├── ProtectedRoute.jsx    # Guard de autenticação
│   │   │   ├── QuoteCard.jsx         # Exibe frase do ZenQuotes
│   │   │   ├── TaskForm.jsx          # Formulário de tarefa (5 campos)
│   │   │   ├── TaskItem.jsx          # Item da lista (checkbox, badges, ações)
│   │   │   ├── CategoryForm.jsx      # Formulário inline de categoria
│   │   │   ├── ShareModal.jsx        # Modal de compartilhamento
│   │   │   ├── FilterBar.jsx         # Barra de filtros (busca, status, prioridade, categoria)
│   │   │   └── Pagination.jsx        # Paginação numérica
│   │   ├── App.jsx                   # Definição de rotas
│   │   ├── App.css                   # Design system (~500 linhas)
│   │   └── index.css                 # Reset CSS + fonte Inter
│   └── tests/
│       ├── conftest.py               # Fixtures do Selenium (Chrome headless)
│       └── test_selenium.py          # 7 testes E2E ordenados
├── docker-compose.yml                # Orquestração dos 3 serviços
├── .env.example                      # Template de variáveis de ambiente
├── .github/workflows/ci.yml          # Pipeline CI do GitHub Actions
├── .gitignore
└── README.md
```

---

## Modelos de Dados

### Category

| Campo | Tipo | Observações |
|-------|------|-------------|
| id | BigAutoField | Chave primária |
| name | CharField(100) | Único por dono (`unique_together`) |
| owner | FK → User | CASCADE ao deletar |
| created_at | DateTimeField | Preenchido automaticamente |

### Task

| Campo | Tipo | Observações |
|-------|------|-------------|
| id | BigAutoField | Chave primária |
| title | CharField(255) | Obrigatório |
| description | TextField | Opcional |
| is_completed | BooleanField | Padrão: False |
| priority | CharField | `low` / `medium` / `high` |
| due_date | DateField | Opcional |
| owner | FK → User | CASCADE ao deletar |
| category | FK → Category | SET_NULL ao deletar |
| created_at | DateTimeField | Preenchido automaticamente |
| updated_at | DateTimeField | Atualizado a cada save |

### TaskShare

| Campo | Tipo | Observações |
|-------|------|-------------|
| id | BigAutoField | Chave primária |
| task | FK → Task | CASCADE ao deletar |
| shared_with | FK → User | CASCADE ao deletar |
| permission | CharField | `view` ou `edit` |
| created_at | DateTimeField | Preenchido automaticamente |

**Constraint:** `unique_together = ('task', 'shared_with')` — impede compartilhar a mesma tarefa duas vezes com o mesmo usuário.

---

## Sistema de Compartilhamento

Esse foi um dos pontos que mais exigiu atenção no projeto. Implementei dois níveis de permissão:

| Permissão | Visualizar | Editar | Deletar | Compartilhar |
|-----------|:----------:|:------:|:-------:|:------------:|
| **Dono** | ✅ | ✅ | ✅ | ✅ |
| **Edit** | ✅ | ✅ | ❌ | ❌ |
| **View** | ✅ | ❌ | ❌ | ❌ |

**Como funciona na prática:**

- Somente o **dono** da tarefa pode compartilhar, revogar compartilhamento ou deletar
- Na tela **"Minhas Tarefas"**, o usuário vê apenas suas tarefas próprias
- Na tela **"Compartilhadas Comigo"**, aparecem apenas tarefas de outros usuários que foram compartilhadas com ele
- Cada tarefa compartilhada mostra um badge com o nível de permissão (`✏️ pode editar` ou `👁️ somente leitura`)
- Se a permissão é `edit`, o usuário pode alterar o conteúdo da tarefa e marcar como concluída
- Se a permissão é `view`, o checkbox fica desabilitado e não há botão de edição

**No backend**, a proteção é feita com 3 classes de permissão DRF composáveis:
- `IsTaskOwner` — apenas o dono
- `IsTaskOwnerOrSharedView` — dono ou qualquer compartilhamento (view/edit)
- `IsTaskOwnerOrSharedEdit` — dono ou compartilhamento com permissão `edit`

Cada action do ViewSet usa a classe apropriada, garantindo que a segurança não depende do frontend.

---

## Integração com API Externa

Integrei o [ZenQuotes.io](https://zenquotes.io/) para exibir frases motivacionais no dashboard. Escolhi essa API por ser gratuita, sem necessidade de chave, e retornar dados em JSON.

**Padrão de arquitetura:**

```
ProductivityTipView (view fina)
    └── ProductivityTipService (service layer)
            └── requests.get("https://zenquotes.io/api/random")
```

**Por que usei service layer?**

Optei por isolar a chamada HTTP numa classe de serviço separada da view. Fiz isso por três motivos:

1. **Testabilidade** — nos testes, faço mock do `requests.get` e valido a lógica de parsing e fallback sem depender da API real
2. **Substituibilidade** — se um dia precisar trocar a ZenQuotes por outra API, só altero o service, a view nem percebe
3. **Resiliência** — se a API externa estiver fora do ar, o service retorna uma frase padrão em vez de estourar um erro 500:

```json
{"quote": "Stay focused and keep going!", "author": "System"}
```

Isso garante que o dashboard nunca quebre por causa de uma dependência externa.

---

## Testes

### Backend — pytest (61 testes)

```bash
# Rodar todos os testes dentro do Docker
docker-compose exec backend pytest

# Com saída detalhada
docker-compose exec backend pytest -v

# Rodar apenas um módulo específico
docker-compose exec backend pytest apps/tasks/tests/test_sharing.py -v
```

| App | Cobertura |
|-----|-----------|
| **users** | Registro (validações, duplicatas, senhas fracas), login (sucesso/falha), refresh de token, perfil /me, busca de usuários |
| **categories** | CRUD completo, escopo por dono (não vê categorias de outros), constraint de nome único |
| **tasks** | CRUD completo, permissões por action, compartilhamento (criar, duplicar, auto-share, revogar), permissões granulares (view/edit/delete), filtragem combinada, paginação |
| **integrations** | Service layer (API sucesso, erro de conexão, JSON malformado), view (autenticado retorna quote, não autenticado retorna 401) |

Usei `force_authenticate()` nas fixtures em vez de gerar tokens JWT reais. Isso acelera os testes significativamente e testa a lógica de negócios sem depender do fluxo de autenticação.

### Frontend — Selenium (7 testes E2E)

```bash
# Pré-requisito: Docker Compose rodando + Chrome/chromedriver instalados na máquina
pip install selenium pytest
pytest frontend/tests/test_selenium.py -v
```

| Teste | Fluxo validado |
|-------|---------------|
| Registro | Preenche formulário → redireciona para login |
| Login | Credenciais → redireciona para dashboard |
| Criar tarefa | Abre formulário → submete → tarefa aparece na lista |
| Toggle de conclusão | Clica no checkbox → muda visualmente |
| Criar categoria | Abre formulário → submete → categoria aparece na lista |
| Filtrar tarefas | Aplica filtro → resultados atualizam |
| Logout | Clica no botão → redireciona para login |

Os testes E2E exigem Chrome e chromedriver instalados localmente. Optei por não incluí-los no CI porque precisariam de um setup mais complexo (Selenium Grid ou Chrome headless no container), e para o escopo do projeto a execução local é suficiente.

---

## CI/CD

Pipeline configurado com **GitHub Actions**, disparado em push e pull request na branch `main`:

| Job | O que faz |
|-----|-----------|
| **Backend** | Python 3.12 + PostgreSQL 16 (service container) → `pip install` → `migrate` → `pytest` |
| **Frontend** | Node 20 → `npm ci` → `npm run build` (valida que o build compila sem erros) |

O pipeline garante que o backend sempre passa nos 61 testes e que o frontend compila sem erros antes de qualquer merge.

---

## Decisões Técnicas e Justificativas

### Por que Django e não FastAPI?

Django é o framework Python que mais domino. O DRF oferece ViewSets, serializers, permissions e filtros prontos — tudo o que esse projeto precisa. FastAPI seria uma boa alternativa, mas pra esse escopo o DRF me deu mais produtividade sem sacrificar nada.

### Por que model User padrão do Django?

O projeto não precisa de campos customizados no usuário (como foto de perfil ou telefone). Usar o `auth.User` nativo evita complexidade desnecessária. Nos models, referencio via `settings.AUTH_USER_MODEL` para seguir as boas práticas e permitir trocar no futuro sem reescrever migrações.

### Por que JWT e não sessões?

A aplicação é uma SPA em React que roda em porta diferente do backend. Sessões baseadas em cookies teriam problemas de CORS e complicariam o setup. JWT é stateless, funciona naturalmente com SPAs, e o SimpleJWT já integra direto com o DRF. Implementei refresh silencioso no Axios com interceptor que enfileira requisições concorrentes durante o refresh.

### Por que CSS puro e não Tailwind/Material UI?

Queria controle total sobre o design system e evitar dependência de framework CSS. O resultado é um arquivo `App.css` organizado com variáveis CSS, design tokens e media queries — sem nenhuma classe utilitária externa. Isso também mantém o bundle menor.

### Por que sem Redux?

O estado global da aplicação se resume a "quem está logado". O `AuthContext` com React Context API resolve isso perfeitamente. Cada página gerencia seu próprio estado local com `useState` + `useEffect`. Redux seria over-engineering pra esse escopo.

### Por que sem Redis e Celery?

Não existe nenhuma operação assíncrona ou pesada que justifique uma fila de tarefas. A chamada à API externa (ZenQuotes) é síncrona e rápida (timeout de 5s com fallback). Adicionar Redis + Celery só aumentaria a complexidade do Docker Compose sem benefício real.

### Por que monorepo?

Backend e frontend no mesmo repositório simplifica tudo: um único `docker-compose.yml`, um único pipeline de CI, e visão completa do projeto em um só lugar. Para um projeto desse tamanho, não faz sentido separar em repos.

### Por que `npm ci` no Dockerfile e não `npm install`?

`npm ci` usa o `package-lock.json` para instalar versões exatas, garantindo builds determinísticos. `npm install` pode resolver versões ligeiramente diferentes em máquinas diferentes, o que quebra reprodutibilidade.

### Por que `force_authenticate` nos testes?

Gerar tokens JWT reais nos testes é lento e testa o SimpleJWT (que já tem seus próprios testes), não a minha lógica de negócios. `force_authenticate` pula o middleware de auth e vai direto pro ViewSet. Os testes de auth (login, refresh) testam os tokens separadamente.

### Por que `select_related` nas querysets?

Os models Task e Category têm ForeignKeys para User. Sem `select_related`, cada serialização faria N+1 queries. Com ele, o Django faz JOIN na query inicial e resolve tudo em uma ida só ao banco.

---

## Histórico de Commits

Segui uma estratégia de commits pequenos e sequenciais no `main`, cada um adicionando uma feature completa e funcional:

| # | Mensagem | Escopo |
|---|----------|--------|
| 1 | `chore: project scaffolding and Docker setup` | Docker Compose, Dockerfiles, settings.py, Vite shell |
| 2 | `feat(backend): user registration and JWT auth` | App users + testes |
| 3 | `feat(backend): category CRUD` | App categories + testes |
| 4 | `feat(backend): task CRUD with custom permissions` | App tasks + testes |
| 5 | `feat(backend): task sharing with permission enforcement` | Model TaskShare + permissões + testes |
| 6 | `feat(backend): filtering and pagination` | django-filter, paginação + testes |
| 7 | `feat(backend): external API integration` | App integrations + service layer + testes |
| 8 | `feat(frontend): auth pages and context` | Login, Register, AuthContext, Navbar |
| 9 | `feat(frontend): dashboard with stats and quote` | Dashboard, QuoteCard |
| 10 | `feat(frontend): task list with CRUD and toggle` | TaskList, TaskForm, TaskItem |
| 11 | `feat(frontend): categories and sharing UI` | Categories, SharedTasks, ShareModal |
| 12 | `feat(frontend): filtering and pagination` | FilterBar, Pagination |
| 13 | `test(e2e): Selenium end-to-end tests` | 7 testes E2E |
| 14 | `ci: GitHub Actions workflow` | Pipeline CI |
| 15 | `docs: README completo` | Este arquivo |

---

## Variáveis de Ambiente

O arquivo `.env.example` contém todos os valores padrão para rodar localmente:

```bash
# PostgreSQL
POSTGRES_DB=todo_db
POSTGRES_USER=todo_user
POSTGRES_PASSWORD=todo_pass
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Django
DJANGO_SECRET_KEY=change-me-in-production
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=*

# Frontend
VITE_API_URL=http://localhost:8000/api
```

> **Nota:** Para produção, troque o `DJANGO_SECRET_KEY` por uma chave segura de 50+ caracteres e defina `DJANGO_DEBUG=False`.

---

## Comandos Úteis

```bash
# Ver logs de um serviço específico
docker-compose logs backend
docker-compose logs frontend

# Abrir shell Django dentro do container
docker-compose exec backend python manage.py shell

# Ver status das migrações
docker-compose exec backend python manage.py showmigrations

# Rodar testes de um app específico
docker-compose exec backend pytest apps/tasks/tests/ -v

# Rebuild apenas um serviço
docker-compose up --build backend -d
```
