import networkx as nx
import math
import heapq

INFTY = math.inf

def test():
    G = nx.DiGraph()

    G.add_edge('A', 'B', edge_weight=3)
    G.add_edge('A', 'D', edge_weight=5)
    G.add_edge('B', 'C', edge_weight=7)
    G.add_edge('D', 'C', edge_weight=3)
    G.add_edge('C', 'E', edge_weight=2)
    G.add_edge('D', 'F', edge_weight=1)
    G.add_edge('F', 'E', edge_weight=3)

    print(dijkstra(G, "A", "E"))

def iterative_step(G):
    node_data = G.nodes(data=True)

    # STEP 1: choose the node with the smallest node_weight
    current_node = "" # node with the smallest node_weight
    for node in G.nodes():
        if node_data[node]["visited"] == False: # don't even consider them if they have already been visited
            if current_node == "": # only happens in the first loop cycle
                current_node = node
            else:
                if node_data[node]["node_weight"] <= node_data[current_node]["node_weight"]:
                    current_node = node
    # print(current_node)

    # STEP 2: visit its neighbors
    for neighbor in G.neighbors(current_node):
        if not node_data[neighbor]["visited"]:
            # print(f"NBR: {neighbor}")
            new_cumulative_sum = node_data[current_node]["node_weight"] + G.get_edge_data(current_node, neighbor)["edge_weight"]
            if (new_cumulative_sum) <= node_data[neighbor]["node_weight"]:
                node_data[neighbor]["node_weight"] = new_cumulative_sum
                # print(f"idk: {current_node}")
                node_data[neighbor]["prev_node"] = current_node
    node_data[current_node]["visited"] = True

    # print(f"{node}, {node_data}")
    # print("---")

def dijkstra(G, starting_node, ending_node):
    G.nodes[starting_node]["node_weight"] = 0

    node_data = G.nodes(data=True)

    for node in G.nodes():
        node_data[node]["visited"] = False
        if node != starting_node:
            node_data[node]["node_weight"] = INFTY

    number_of_visited_nodes = 0
    while number_of_visited_nodes != len(G.nodes): 
        iterative_step(G)
        number_of_visited_nodes += 1

    heap = []
    heapq.heapify(heap)
    heapq.heappush(heap, (0, starting_node))
    # while heap.
    # print(heap)

    final_path_reversed = [ending_node]
    position = ending_node
    while position != starting_node:
        # print(f"{position}")
        final_path_reversed.append(node_data[position]["prev_node"])
        position = node_data[position]["prev_node"]
    print(f"The final path is: {final_path_reversed[::-1]}")

    return G.nodes[ending_node]["node_weight"]

#################################
#################################
#################################

def closest_neighbor(G, starting_node):
    closest_node = ""
    for node in G.neighbors(starting_node):
        if closest_node == "":
            closest_node = node
        else:
            if G.get_edge_data(starting_node, node)['weight'] <= G.get_edge_data(starting_node, closest_node)['weight']:
                closest_node = node
        # print(node)
    return (closest_node, G.get_edge_data(starting_node, closest_node)['weight'])


def greedy_dijkstra(G, starting_node, ending_node):
    total_distance = 0
    final_path = [starting_node]
    current_node = starting_node

    # final_path.append("TESTING")
    # print(final_path[-1])

    while final_path[-1] != ending_node:
        closest_neighbor(G, current_node)
        data = closest_neighbor(G, current_node)
        final_path.append(data[0])
        total_distance += data[1]
        current_node = data[0]

    return final_path, total_distance

# test()
