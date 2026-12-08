# Lumina - Plataforma de Curadoria Digital Pedagógica

## Descrição do Sistema (A0 e A1)
O Lumina é uma plataforma SaaS institucional voltada para escolas de educação infantil. Seu objetivo é combater a sobrecarga de conteúdos digitais, oferecendo um acervo de planos de aula (Trilhas) compostos por materiais educacionais (vídeos, cartilhas em PDF, jogos interativos) que passam por curadoria pedagógica antes da aplicação em sala.

## Arquitetura NoSQL (Modelo de Agregação Puro)
O banco de dados foi modelado no **MongoDB** seguindo o princípio da desnormalização e do modelo de agregação puro.

1. **`usuarios`:** Armazena dados de autenticação e controle de acesso (`curador` vs. `colaborador`). Mantida isolada por questões de segurança e para futura integração de cache de login.
2. **`trilhas`:** Coleção principal (Agregado). Cada documento de trilha embute os dados do criador e o array completo de `materiais`. Isso garante leitura instantânea da tela do plano de aula e aproveita o polimorfismo do NoSQL para armazenar vídeos, PDFs e jogos com atributos técnicos distintos dentro da mesma estrutura.

## Funcionalidades Implementadas (A2)
* **Pipeline 1 (Ranking de Temas Pedagógicos):** Desmembra os arrays de materiais e tags (`$unwind`) para contabilizar (`$group`) os assuntos mais frequentes entre os conteúdos aprovados.
* **Pipeline 2 (Painel de Prontidão das Trilhas):** Analisa os materiais internamente sem desmembrar os documentos (`$filter`, `$size`), calcula o percentual de aprovação e classifica cada trilha automaticamente (`$switch`).

## Evolução da Arquitetura: Redis (A3) e Interface Integrada

Para suportar alta velocidade de leitura e métricas em tempo real sem sobrecarregar o banco principal, a aplicação passou a adotar **persistência poliglota**, integrando o **Redis Cloud** por meio de uma API em **FastAPI** (`api.py`) consumida por uma interface web em **Streamlit** (`app.py`).

* **Barreira de Login (Bloom Filter):** Verifica em memória se um e-mail existe antes de consultar o MongoDB, evitando buscas desnecessárias no disco.
* **Cache de Sessão com TTL:** Armazena temporariamente o perfil do usuário autenticado por 300 segundos (*Cache Hit* direto na RAM após o primeiro acesso).
* **Usuários Únicos Diários (HyperLogLog):** Contabiliza quantos usuários distintos acessaram a plataforma no dia com consumo fixo de memória.
* **Popularidade das Trilhas (Count-Min Sketch):** Estima em tempo real a frequência de visualizações de cada trilha pedagógica.

## Modelagem em Grafos: Neo4j (A4)

Para viabilizar análises de relacionamento e futuras recomendações pedagógicas (A5), foi modelado um grafo no **Neo4j AuraDB** (`neo4j_a4.py`) representando a rede de interações da plataforma:

* **Vértices (3 tipos):** `Usuario`, `Trilha` e `Tag`.
* **Relacionamentos (4 tipos):** `CRIOU`, `VISUALIZOU`, `AVALIOU` (com propriedade `nota`) e `POSSUI_TAG`.

## Como Executar a Aplicação Localmente

1. Instale as dependências: `python -m pip install -r requirements.txt`
2. Crie um arquivo `.env` na raiz com as credenciais (`MONGO_URI`, `REDIS_PASSWORD`, `NEO4J_URI`, `NEO4J_USERNAME`, `NEO4J_PASSWORD`).
3. Inicie a API em um terminal: `python -m uvicorn api:app --reload`
4. Inicie a interface em outro terminal: `python -m streamlit run app.py`

## Evidências de Execução
Criação das Coleções
<img width="1846" height="863" alt="image" src="https://github.com/user-attachments/assets/b3df1312-fee5-41fc-8dad-56f8be395ef6" />
Execução da Primeira Funcionalidade
<img width="1822" height="836" alt="image" src="https://github.com/user-attachments/assets/13bf6db7-2926-4875-b54d-f15a4f552e75" />
Execução da Segunda Funcionalidade
<img width="1831" height="878" alt="image" src="https://github.com/user-attachments/assets/b93efd34-d2a8-402b-8397-556d5af0a63a" />

### Documentação da API (FastAPI / Swagger)
<img width="1668" height="902" alt="image" src="https://github.com/user-attachments/assets/60d641ea-af64-42a7-b8ae-d9cbdaf26666" />

### Interface Web (Streamlit + FastAPI + Redis)
<img width="1594" height="1021" alt="image" src="https://github.com/user-attachments/assets/00c60bad-c764-418e-b0a6-f995e63a1552" />
<img width="1402" height="865" alt="image" src="https://github.com/user-attachments/assets/5c8a9306-171f-4b5a-bc45-653109e0ad45" />
<img width="1813" height="884" alt="image" src="https://github.com/user-attachments/assets/ba2b960b-beb9-498e-a106-c39738147458" />
<img width="1818" height="841" alt="image" src="https://github.com/user-attachments/assets/3854410e-615c-441e-b03e-50e8b366f797" />

### Grafo no Neo4j AuraDB (A4)
<img width="1584" height="625" alt="visualisation (2)" src="https://github.com/user-attachments/assets/a11643bf-99d4-404b-b219-03ae5095cb0d" />

## Análise Avançada de Grafos: Neo4j (A5)

A partir do grafo modelado na A4, foram implementadas duas funcionalidades analíticas integradas à API (`api.py`) e exibidas em uma nova aba no Streamlit (`app.py`):

* **Motor de Recomendação Híbrido (`/grafos/recomendacoes/{email}`):** Sugere novas trilhas para um professor combinando **conteúdo (tags em comum)** e **filtragem colaborativa** (trilhas visualizadas por outros professores com interesses semelhantes).
* **Análise de Centralidade (`/grafos/centralidade`):** Calcula o *Degree Centrality* (grau de conexões) das trilhas e tags para identificar os conteúdos e temas mais influentes da rede.

### Evidência da Análise de Grafos (A5)
<img width="1549" height="840" alt="image" src="https://github.com/user-attachments/assets/0fdfe450-f2f6-4e66-b6bb-1ca178ddbf47" />


