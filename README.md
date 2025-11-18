# Bank Customer API

API para gerenciamento de clientes bancários, com geração de dados
realistas usando Faker, controle por `owner_id` via Header `X-User-ID` e
CRUD completo de usuários.

## 🚀 Produção

**Base URL:**\
https://santander-dev-api-alternative-production.up.railway.app/

**Swagger UI:**\
https://santander-dev-api-alternative-production.up.railway.app/docs

------------------------------------------------------------------------

## 📌 Funcionalidades

-   CRUD completo de usuários bancários
-   Seed de dados realistas usando Faker
-   Controle de dados por *owner* via header `X-User-ID`
-   Estatísticas agregadas (saldo total, média, limite total)
-   Banco de dados em memória
-   Exemplos completos de modelos Pydantic

------------------------------------------------------------------------

## 🔑 Autenticação por Header

Todas as rotas (exceto `/` health check) exigem:

    X-User-ID: algum_identificador

Cada owner tem seu próprio conjunto isolado de dados.

------------------------------------------------------------------------

## 📦 Endpoints Principais

### Seed

-   `POST /seed` --- Gera dados iniciais (se ainda não existir)
-   `POST /seed/reset` --- Reseta e regenera os dados
-   `DELETE /seed` --- Remove todos os dados do owner atual

### Users

-   `POST /users/` --- Cria usuário
-   `GET /users/` --- Lista todos os usuários
-   `GET /users/{user_id}` --- Busca usuário
-   `PUT /users/{user_id}` --- Atualiza usuário
-   `DELETE /users/{user_id}` --- Remove usuário

### Analytics

-   `GET /stats` --- Retorna estatísticas dos usuários do owner

------------------------------------------------------------------------

## 🛠️ Tecnologias

-   FastAPI
-   Pydantic v2
-   Faker (pt_BR)
-   Python 3.11+
-   Uvicorn

------------------------------------------------------------------------

## ▶️ Rodar localmente

``` bash
pip install -r requirements.txt
uvicorn main:app --reload
```

------------------------------------------------------------------------

## 🧪 Teste rápido

``` bash
curl -H "X-User-ID: teste"      https://santander-dev-api-alternative-production.up.railway.app/users/
```

------------------------------------------------------------------------

## 📄 Licença

Código livre para estudos e uso pessoal.
