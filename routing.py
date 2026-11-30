def build_graph(network: dict) -> dict:
    graph = {}
    # network["routers"] — это словарь, ключи — имена роутеров
    for router in network["routers"]:
        graph[router] = []

    for link in network["links"]:
        first = link["from"]
        second = link["to"]
        cost = link["cost"]
        graph[first].append((second, cost))
        graph[second].append((first, cost))  # двунаправленный канал
    return graph


def shortest_path(graph: dict, start: str, end: str):
    distances = {}
    previous = {}
    unvisited = []

    for node in graph:
        distances[node] = float("inf")
        previous[node] = None
        unvisited.append(node)

    if start not in graph or end not in graph:
        return [], float("inf")

    distances[start] = 0

    while unvisited:
        current = None
        for node in unvisited:
            if current is None:
                current = node
            elif distances[node] < distances[current]:
                current = node

        if current is None or distances[current] == float("inf"):
            break
        if current == end:
            break

        unvisited.remove(current)

        for neighbor, cost in graph[current]:
            new_distance = distances[current] + cost
            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current

    # восстановление пути
    path = []
    current = end
    while current is not None:
        path.append(current)
        current = previous[current]
    path.reverse()

    if distances[end] == float("inf"):
        return [], float("inf")

    return path, distances[end]


def print_routing_table(graph: dict, start: str):
    print("\nROUTING TABLE от", start)
    print(f"{'Destination':<20}{'Next hop':<20}{'Cost':<10}")
    print("-" * 50)
    for dest in graph:
        if dest == start:
            continue
        path, cost = shortest_path(graph, start, dest)
        if path:
            next_hop = path[1] if len(path) > 1 else dest
            print(f"{dest:<20}{next_hop:<20}{cost:<10}")
        else:
            print(f"{dest:<20}{'-':<20}{'∞':<10}")

# --- Блок для проверки работы алгоритма ---
if __name__ == "__main__":
    import json
    
    # Загружаем топологию
    with open("network.json", encoding="utf-8") as f:
        network = json.load(f)
        
    # Строим граф
    graph = build_graph(network)
    
    # Ищем путь и выводим результат
    print("Путь Router1 -> WirelessRouter:")
    print(shortest_path(graph, "Router1", "WirelessRouter"))
    
    # Печатаем таблицу маршрутизации
    print_routing_table(graph, "Router1")