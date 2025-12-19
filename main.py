import heapq
import sys
from collections import defaultdict

class TransportGraph:
    def __init__(self):
        self.stations = {}
        self.edges = defaultdict(list)
        self.matrix = {}
        self.index_map = {}
        self.reverse_map = {}
        
    def add_station(self, name):
        if name not in self.stations:
            idx = len(self.stations)
            self.stations[name] = idx
            self.index_map[name] = idx
            self.reverse_map[idx] = name
    
    def add_route(self, from_station, to_station, weight):
        self.add_station(from_station)
        self.add_station(to_station)
        self.edges[from_station].append((to_station, weight))
        self.edges[to_station].append((from_station, weight))
        self.matrix[(from_station, to_station)] = weight
        self.matrix[(to_station, from_station)] = weight
    
    def shortest_path_Dijkstra(self, start):
        if start not in self.stations:
            return {}
        
        distances = {station: float('inf') for station in self.stations}
        distances[start] = 0
        pq = [(0, start)]
        visited = set()
        
        while pq:
            dist, current = heapq.heappop(pq)
            if current in visited:
                continue
            visited.add(current)
            
            for neighbor, weight in self.edges[current]:
                new_dist = dist + weight
                if new_dist < distances[neighbor]:
                    distances[neighbor] = new_dist
                    heapq.heappush(pq, (new_dist, neighbor))
        
        return distances
    
    def shortest_path_BellmanFord(self, start):
        if start not in self.stations:
            return {}
        
        distances = {station: float('inf') for station in self.stations}
        distances[start] = 0
        
        for _ in range(len(self.stations) - 1):
            updated = False
            for u in self.stations:
                if distances[u] == float('inf'):
                    continue
                for v, weight in self.edges[u]:
                    if distances[u] + weight < distances[v]:
                        distances[v] = distances[u] + weight
                        updated = True
            if not updated:
                break
        
        for u in self.stations:
            if distances[u] == float('inf'):
                continue
            for v, weight in self.edges[u]:
                if distances[u] + weight < distances[v]:
                    raise ValueError("Обнаружен отрицательный цикл")
        
        return distances
    
    def all_pairs_shortest_paths_FloydWarshall(self):
        n = len(self.stations)
        dist = [[float('inf')] * n for _ in range(n)]
        
        for i in range(n):
            dist[i][i] = 0
        
        for (u, v), weight in self.matrix.items():
            i = self.stations[u]
            j = self.stations[v]
            dist[i][j] = weight
        
        for k in range(n):
            for i in range(n):
                for j in range(n):
                    if dist[i][k] != float('inf') and dist[k][j] != float('inf'):
                        dist[i][j] = min(dist[i][j], dist[i][k] + dist[k][j])
        
        result = {}
        for i in range(n):
            for j in range(n):
                if i != j and dist[i][j] != float('inf'):
                    u = self.reverse_map[i]
                    v = self.reverse_map[j]
                    result[(u, v)] = dist[i][j]
        
        return result

class NetworkOptimizer:
    def __init__(self, graph):
        self.graph = graph
    
    def minimum_spanning_tree_Kruskal(self):
        edges = []
        for u in self.graph.stations:
            for v, weight in self.graph.edges[u]:
                if u < v:
                    edges.append((weight, u, v))
        
        edges.sort()
        parent = {station: station for station in self.graph.stations}
        
        def find(x):
            if parent[x] != x:
                parent[x] = find(parent[x])
            return parent[x]
        
        def union(x, y):
            root_x = find(x)
            root_y = find(y)
            if root_x != root_y:
                parent[root_x] = root_y
                return True
            return False
        
        mst = []
        total_weight = 0
        
        for weight, u, v in edges:
            if union(u, v):
                mst.append((u, v, weight))
                total_weight += weight
            if len(mst) == len(self.graph.stations) - 1:
                break
        
        return mst, total_weight
    
    def minimum_spanning_tree_Prim(self):
        if not self.graph.stations:
            return [], 0
        
        start = list(self.graph.stations.keys())[0]
        visited = set([start])
        mst = []
        total_weight = 0
        edges = [(weight, start, to) for to, weight in self.graph.edges[start]]
        heapq.heapify(edges)
        
        while edges and len(visited) < len(self.graph.stations):
            weight, u, v = heapq.heappop(edges)
            if v in visited:
                continue
            
            visited.add(v)
            mst.append((u, v, weight))
            total_weight += weight
            
            for neighbor, w in self.graph.edges[v]:
                if neighbor not in visited:
                    heapq.heappush(edges, (w, v, neighbor))
        
        return mst, total_weight

def build_city_network():
    graph = TransportGraph()
    
    stations_data = [
        "Центр. вокзал", "Пл. Ленина", "Автостанция-1", "Университет",
        "Вокзал-Северный", "Автостанция-2", "Парковая", "Портовая"
    ]
    
    routes_data = [
        ("Центр. вокзал", "Пл. Ленина", 1.2),
        ("Центр. вокзал", "Автостанция-1", 3.5),
        ("Центр. вокзал", "Вокзал-Северный", 4.0),
        ("Пл. Ленина", "Автостанция-1", 2.1),
        ("Пл. Ленина", "Университет", 0.8),
        ("Пл. Ленина", "Автостанция-2", 3.0),
        ("Пл. Ленина", "Парковая", 1.5),
        ("Автостанция-1", "Автостанция-2", 5.4),
        ("Автостанция-1", "Портовая", 4.2),
        ("Университет", "Вокзал-Северный", 2.7),
        ("Университет", "Автостанция-2", 1.9),
        ("Вокзал-Северный", "Парковая", 3.3),
        ("Вокзал-Северный", "Портовая", 6.0),
        ("Автостанция-2", "Парковая", 2.5)
    ]
    
    for station in stations_data:
        graph.add_station(station)
    
    for from_s, to_s, weight in routes_data:
        graph.add_route(from_s, to_s, weight)
    
    return graph

def main():
    print("=" * 70)
    print("ОПТИМИЗАЦИЯ ГОРОДСКОЙ ТРАНСПОРТНОЙ СЕТИ")
    print("=" * 70)
    
    graph = build_city_network()
    optimizer = NetworkOptimizer(graph)
    
    print("\n1. КРАТЧАЙШИЕ ПУТИ ОТ 'ЦЕНТР. ВОКЗАЛ':")
    print("-" * 50)
    
    dijkstra_result = graph.shortest_path_Dijkstra("Центр. вокзал")
    print("Алгоритм Дейкстры:")
    for station, dist in sorted(dijkstra_result.items()):
        if dist != float('inf'):
            print(f"  {station}: {dist:.1f} км")
    
    print("\n2. ПРОВЕРКА НА ОТРИЦАТЕЛЬНЫЕ ЦИКЛЫ:")
    print("-" * 50)
    try:
        bellman_result = graph.shortest_path_BellmanFord("Центр. вокзал")
        print("Алгоритм Беллмана-Форда выполнен успешно")
        print("(отрицательных циклов не обнаружено)")
    except ValueError as e:
        print(f"Ошибка: {e}")
    
    print("\n3. МАТРИЦА КРАТЧАЙШИХ РАССТОЯНИЙ (Флойд-Уоршелл):")
    print("-" * 50)
    floyd_result = graph.all_pairs_shortest_paths_FloydWarshall()
    sample_pairs = [
        ("Центр. вокзал", "Портовая"),
        ("Университет", "Парковая"),
        ("Автостанция-1", "Автостанция-2")
    ]
    for u, v in sample_pairs:
        if (u, v) in floyd_result:
            print(f"  {u} → {v}: {floyd_result[(u, v)]:.1f} км")
    
    print("\n4. МИНИМАЛЬНАЯ ТРАНСПОРТНАЯ СЕТЬ:")
    print("-" * 50)
    
    mst_kruskal, weight_kruskal = optimizer.minimum_spanning_tree_Kruskal()
    print("Алгоритм Крускала:")
    for u, v, w in mst_kruskal:
        print(f"  {u} — {v}: {w} км")
    print(f"  Суммарная длина: {weight_kruskal:.1f} км")
    
    print("\nАлгоритм Прима:")
    mst_prim, weight_prim = optimizer.minimum_spanning_tree_Prim()
    for u, v, w in mst_prim:
        print(f"  {u} — {v}: {w} км")
    print(f"  Суммарная длина: {weight_prim:.1f} км")
    
    print("\n5. АНАЛИЗ СВЯЗНОСТИ:")
    print("-" * 50)
    
    test_stations = ["Центр. вокзал", "Портовая", "Университет"]
    for station in test_stations:
        distances = graph.shortest_path_Dijkstra(station)
        reachable = sum(1 for d in distances.values() if d != float('inf'))
        print(f"  Из '{station}' достижимо {reachable} станций")
    
    print("\n6. ОПТИМАЛЬНЫЕ МАРШРУТЫ:")
    print("-" * 50)
    
    routes_to_check = [
        ("Центр. вокзал", "Портовая"),
        ("Пл. Ленина", "Вокзал-Северный"),
        ("Автостанция-1", "Университет")
    ]
    
    for start, end in routes_to_check:
        if start in graph.stations and end in graph.stations:
            distances = graph.shortest_path_Dijkstra(start)
            if distances[end] != float('inf'):
                print(f"  {start} → {end}: {distances[end]:.1f} км")
            else:
                print(f"  {start} → {end}: маршрут отсутствует")

if __name__ == "__main__":
    main()