import heapq
import networkx as nx
import matplotlib.pyplot as plt


# função que lê e armazena o grafo em memória, usando listas de adjacências
def carregar_grafo(arquivo_vertices, arquivo_arestas):
    grafo = {}

    # ler os vértices
    with open(arquivo_vertices, 'r', encoding='utf-8') as f:
        for linha in f:
            vertice = linha.strip()
            if vertice and vertice not in grafo:
                grafo[vertice] = [] # inicializa a lista de adjacências vazia para o vértice

    # ler as arestas (grafo não direcionado)
    with open(arquivo_arestas, 'r', encoding='utf-8') as f:
        for linha in f:
            if linha.strip():
                # está no formato (bairro_a,bairro_b,distancia)
                partes = linha.strip().split(',')
                if len(partes) == 3:
                    u = partes[0].strip()
                    v = partes[1].strip()
                    peso = float(partes[2].strip())

                    # adiciona a aresta nos dois sentidos (não direcionado)
                    if u in grafo and v in grafo:
                        grafo[u].append((v, peso))
                        grafo[v].append((u, peso))

    return grafo

# função que gerencia a implementação do Dijkstra e aplicação
# retorna as distâncias mínimas e o dicionário de predecessores para montar a árvore
def dijkstra(grafo, origem):
    # inicializa todas as distâncias como infinito, exceto a origem (distância 0)
    distancias = {vertice: float('inf') for vertice in grafo}
    distancias[origem] = 0

    # dicionário para rastrear o caminho percorrido (árvore de caminhos mínimos)
    predecessores = {vertice: None for vertice in grafo}

    # fila de prioridade usando min-heap armazenando tuplas (distancia_acumulada, vertice)
    fila_prioridade = [(0, origem)]

    while fila_prioridade:
        # extrai o vértice com a menor distância atual
        dist_atual, vertice_atual = heapq.heappop(fila_prioridade)

        # se a distância extraída for maior que a registrada, ignora (caminho obsoleto)
        if dist_atual > distancias[vertice_atual]:
            continue

        # analisa os vizinhos do vértice atual
        for vizinho, peso in grafo[vertice_atual]:
            distancia = dist_atual + peso

            # se encontrou um caminho mais curto para o vizinho, atualiza
            if distancia < distancias[vizinho]:
                distancias[vizinho] = distancia
                predecessores[vizinho] = vertice_atual
                heapq.heappush(fila_prioridade, (distancia, vizinho))

    return distancias, predecessores

# função que faz a plotagem da árvore de caminhos mínimos usando NetworkX
def plotar_arvore_caminhos(predecessores, origem):

    G = nx.DiGraph() # grafo direcionado para mostrar o fluxo da raiz

    for destino, predecessor in predecessores.items():
        if predecessor is not None:
            # adiciona a aresta do predecessor para o destino
            G.add_edge(predecessor, destino)

    plt.figure(figsize=(24, 16))
    # layout que tenta espalhar os nós de forma legível
    pos = nx.spring_layout(G, seed=42, k=1.2, iterations=500)

    # destaca o nó de origem (HU-UFSCar) em vermelho
    cores_nos = ['red' if node == origem else 'skyblue' for node in G.nodes()]

    nx.draw(G, pos, with_labels=True, node_color=cores_nos, node_size=1000,
            font_size=7, font_weight='bold', arrows=False, edge_color='gray')

    plt.title(f"Árvore de Caminhos Mínimos (Raiz: {origem})", fontsize=20)
    plt.show()

# código principal
if __name__ == "__main__":
    # nome dos arquivos de vértices e arestas
    arquivo_v = 'grafo_sao_carlos_vertices.txt'
    arquivo_a = 'grafo_sao_carlos_arestas.txt'

    try:
        # lê e armazena o grafo
        grafo_cidade = carregar_grafo(arquivo_v, arquivo_a)

        # o nó raiz definido é a UFSCar
        raiz = "UFSCar"

        # execução do algoritmo
        distancias_finais, arvore_predecessores = dijkstra(grafo_cidade, raiz)

        # plota a árvore
        print("Gerando a árvore de caminhos mínimos...")
        plotar_arvore_caminhos(arvore_predecessores, raiz)

        # identificação dos 3 bairros mais distantes

        # filtra apenas os bairros que foram alcançados (distância < infinito)
        bairros_alcançados = {b: d for b, d in distancias_finais.items() if d != float('inf') and b != raiz}

        # ordena o dicionário pelas distâncias em ordem decrescente
        bairros_ordenados = sorted(bairros_alcançados.items(), key=lambda x: x[1], reverse=True)

        print("\nResultados:\n")
        print("Os 3 bairros mais distantes do HU-UFSCar são:")
        for i in range(min(3, len(bairros_ordenados))):
            bairro, dist = bairros_ordenados[i]
            print(f"{i+1}º - {bairro}: {dist:.2f} km")

    except FileNotFoundError:
        print("Erro: arquivos não encontrados")