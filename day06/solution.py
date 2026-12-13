from typing import Dict, List, Set, Tuple
from itertools import product
from math import sqrt
from collections import defaultdict

def extract_graph(lines: List[str]) -> Tuple[Set[int], Dict[int, Set[int]]]:
    nodes: Set[int] = set()
    edges: Dict[int, Set[int]] = defaultdict(set)

    for line in lines:
        src_node_str, _, target_nodes_str = line.partition("-")
        src_node = int(src_node_str)
        target_nodes = {int(target_node_str) for target_node_str in target_nodes_str.split(",")}
        nodes |= {src_node} | target_nodes
        edges[src_node] |= target_nodes
        for target_node in target_nodes:
            edges[target_node].add(src_node)

    return nodes, edges

def create_array(nodes: Set[int], edges: Dict[int, Set[int]]) -> Dict[int, Dict[int, int]]:
    corners = list({node for node in nodes if len(edges[node]) == 2})
    edge_length = int(sqrt(len(nodes)))

    array = {i: {j: -1 for j in range(edge_length)} for i in range(edge_length)}

    array[0][0] = corners[0]
    placed_nodes = {corners[0]}

    for i in range(edge_length):
        for j in range(edge_length):
            if i == j == 0:
                continue
            elif i == 0:
                previous_node = array[0][j-1]
                neighbours = edges[previous_node] - placed_nodes
                candidates = {node for node in neighbours if len(edges[node]) < 4}
                assert len(candidates) in {1, 2}
                candidate = candidates.pop()
            elif j == 0:
                node_above = array[i-1][0]
                candidates = edges[node_above] - placed_nodes
                assert len(candidates) == 1
                candidate = candidates.pop()
            else:
                previous_node = array[i][j-1]
                node_above = array[i-1][j]
                intersecting_neighbours = edges[previous_node] & edges[node_above]
                candidates = intersecting_neighbours - placed_nodes
                assert len(candidates) == 1
                candidate = candidates.pop()

            array[i][j] = candidate
            placed_nodes.add(candidate)
    
    return array

def rotate(coordinates: Tuple[int, int], n_quarter_rotations: int) -> Tuple[int, int]:
    i, j = coordinates
    return {
        0: ( i,  j),
        1: (-j,  i),
        2: (-i, -j),
        3: ( j, -i),
    }[n_quarter_rotations % 4]

def mirror(coordinates: Tuple[int, int]) -> Tuple[int, int]:
    i, j = coordinates
    return i, -j

def apply(coordinates: Tuple[int, int], apply_mirror: bool, n_quarter_rotations: int, translation: Tuple[int, int] = (0, 0)) -> Tuple[int, int]:
    coordinates = mirror(coordinates) if apply_mirror else coordinates
    coordinates = rotate(coordinates, n_quarter_rotations)
    coordinates = coordinates[0] + translation[0], coordinates[1] + translation[1]

    return coordinates

def challenge_1(lines: List[str]):
    nodes, edges = extract_graph(lines)
    array = create_array(nodes, edges)

    edge_length = int(sqrt(len(nodes)))
    middle = edge_length // 2

    print(f"Result 1: {array[middle][middle]}")

def challenge_2(lines: List[str]):
    nodes, edges = extract_graph(lines)
    array = create_array(nodes, edges)

    lut = {array[i][j]: (i, j) for i, j in product(range(len(array)), range(len(array)))}

    anchor_coordinates = {
        1: (47, 30),
        2: (29, 59),
        3: (56, 35),
    }

    anchor_source = lut[1]
    anchor = anchor_coordinates[1]

    for mirror in {False, True}:
        for quarter_rotations in range(0, 4):
            anchor_transformed = apply(anchor_source, mirror, quarter_rotations)

            translation = anchor[0] - anchor_transformed[0], anchor[1] - anchor_transformed[1]

            matches = 0

            for target_id, target_coordinates in anchor_coordinates.items():
                actual = lut[target_id]
                actual_transformed = apply(actual, mirror, quarter_rotations, translation=translation)

                if target_coordinates == actual_transformed:
                    matches += 1
                else:
                    assert target_id != 1

            if matches == len(anchor_coordinates):
                result = apply(lut[2026], mirror, quarter_rotations, translation=translation)
                print(f"Result 2: {result[0]},{result[1]}")
                return

def main():
    with open("input.txt", "r") as f:
        lines = [line.strip() for line in f.readlines()]
    challenge_1(lines)
    challenge_2(lines)

if __name__ == "__main__":
    main()
