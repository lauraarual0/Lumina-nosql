import os
from dotenv import load_dotenv
from neo4j import GraphDatabase

load_dotenv()

URI = os.getenv("NEO4J_URI")
AUTH = (os.getenv("NEO4J_USERNAME"), os.getenv("NEO4J_PASSWORD"))

def criar_grafo_lumina(tx):
    # Limpa o banco antes de popular para evitar duplicidade
    tx.run("MATCH (n) DETACH DELETE n")

    # Cria 3 tipos de Vértices (Usuario, Trilha, Tag)
    # e 4 tipos de Relacionamentos (CRIOU, VISUALIZOU, AVALIOU, POSSUI_TAG)
    tx.run("""
        // 1. Vértices: Usuários (Professores e Coordenadores)
        CREATE (u1:Usuario {id: 'u1', nome: 'Laura Silva', email: 'laura.silva@escola.edu.br', perfil: 'coordenadora'})
        CREATE (u2:Usuario {id: 'u2', nome: 'Renan Silva', email: 'renan.silva@escola.edu.br', perfil: 'professor'})
        CREATE (u3:Usuario {id: 'u3', nome: 'Ana Souza', email: 'ana.souza@escola.edu.br', perfil: 'professora'})
        CREATE (u4:Usuario {id: 'u4', nome: 'Carlos Lima', email: 'carlos.lima@escola.edu.br', perfil: 'professor'})
        CREATE (u5:Usuario {id: 'u5', nome: 'Beatriz Alves', email: 'beatriz.alves@escola.edu.br', perfil: 'professora'})

        // 2. Vértices: Trilhas Pedagógicas
        CREATE (t1:Trilha {id: 't1', titulo: 'Semana de Ciências Naturais', faixa_etaria: '4 a 6 anos'})
        CREATE (t2:Trilha {id: 't2', titulo: 'Horta Escolar Sustentável', faixa_etaria: '5 a 7 anos'})
        CREATE (t3:Trilha {id: 't3', titulo: 'Jogos de Lógica e Matemática', faixa_etaria: '6 a 8 anos'})
        CREATE (t4:Trilha {id: 't4', titulo: 'Contação de Histórias e Leitura', faixa_etaria: '4 a 6 anos'})
        CREATE (t5:Trilha {id: 't5', titulo: 'Robótica Desplugada na Infância', faixa_etaria: '6 a 8 anos'})

        // 3. Vértices: Tags Pedagógicas
        CREATE (tag1:Tag {nome: 'natureza'})
        CREATE (tag2:Tag {nome: 'sustentabilidade'})
        CREATE (tag3:Tag {nome: 'logica'})
        CREATE (tag4:Tag {nome: 'alfabetizacao'})
        CREATE (tag5:Tag {nome: 'criatividade'})
        CREATE (tag6:Tag {nome: 'tecnologia'})

        // Relacionamento 1: CRIOU
        CREATE (u1)-[:CRIOU]->(t1)
        CREATE (u2)-[:CRIOU]->(t2)
        CREATE (u3)-[:CRIOU]->(t3)
        CREATE (u4)-[:CRIOU]->(t4)
        CREATE (u5)-[:CRIOU]->(t5)

        // Relacionamento 2: POSSUI_TAG
        CREATE (t1)-[:POSSUI_TAG]->(tag1)
        CREATE (t1)-[:POSSUI_TAG]->(tag2)
        CREATE (t1)-[:POSSUI_TAG]->(tag5)

        CREATE (t2)-[:POSSUI_TAG]->(tag1)
        CREATE (t2)-[:POSSUI_TAG]->(tag2)

        CREATE (t3)-[:POSSUI_TAG]->(tag3)
        CREATE (t3)-[:POSSUI_TAG]->(tag5)

        CREATE (t4)-[:POSSUI_TAG]->(tag4)
        CREATE (t4)-[:POSSUI_TAG]->(tag5)

        CREATE (t5)-[:POSSUI_TAG]->(tag3)
        CREATE (t5)-[:POSSUI_TAG]->(tag6)

        // Relacionamento 3: VISUALIZOU
        CREATE (u1)-[:VISUALIZOU]->(t1)
        CREATE (u1)-[:VISUALIZOU]->(t4)
        CREATE (u2)-[:VISUALIZOU]->(t1)
        CREATE (u2)-[:VISUALIZOU]->(t2)
        CREATE (u2)-[:VISUALIZOU]->(t4)
        CREATE (u3)-[:VISUALIZOU]->(t2)
        CREATE (u3)-[:VISUALIZOU]->(t3)
        CREATE (u3)-[:VISUALIZOU]->(t5)
        CREATE (u4)-[:VISUALIZOU]->(t1)
        CREATE (u4)-[:VISUALIZOU]->(t4)
        CREATE (u5)-[:VISUALIZOU]->(t3)
        CREATE (u5)-[:VISUALIZOU]->(t5)

        // Relacionamento 4: AVALIOU (com propriedade nota para pesar recomendações na A5)
        CREATE (u2)-[:AVALIOU {nota: 5}]->(t1)
        CREATE (u2)-[:AVALIOU {nota: 4}]->(t4)
        CREATE (u3)-[:AVALIOU {nota: 5}]->(t2)
        CREATE (u3)-[:AVALIOU {nota: 5}]->(t5)
        CREATE (u4)-[:AVALIOU {nota: 5}]->(t1)
        CREATE (u5)-[:AVALIOU {nota: 4}]->(t3)
    """)

def verificar_resumo(tx):
    nos = tx.run("MATCH (n) RETURN labels(n)[0] AS tipo, count(n) AS total").data()
    rels = tx.run("MATCH ()-[r]->() RETURN type(r) AS relacionamento, count(r) AS total").data()
    return nos, rels

with GraphDatabase.driver(URI, auth=AUTH) as driver:
    driver.verify_connectivity()
    print("✅ Conectado ao Neo4j AuraDB com sucesso!\n")

    with driver.session() as session:
        session.execute_write(criar_grafo_lumina)
        nos, rels = session.execute_read(verificar_resumo)

        print("📌 Vértices criados no grafo:")
        for n in nos:
            print(f"  - {n['tipo']}: {n['total']}")

        print("\n🔗 Relacionamentos criados no grafo:")
        for r in rels:
            print(f"  - {r['relacionamento']}: {r['total']}")