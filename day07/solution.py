from collections import defaultdict
from typing import Dict, List, Tuple
from dataclasses import dataclass

@dataclass
class Coordinates:
    y: int
    x: int

    def __add__(self, c: Coordinates) -> Coordinates:
        return Coordinates(self.y + c.y, self.x + c.x)

    def __sub__(self, c: Coordinates) -> Coordinates:
        return Coordinates(self.y - c.y, self.x - c.x)


@dataclass
class PositionFrom:
    source: str
    vector: Coordinates

    def resolve(self, source_coordinates: Coordinates) -> Coordinates:
        return source_coordinates + self.vector


@dataclass
class PositionBetween:
    source_a: str
    source_b: str

    def resolve(self, source_a_coordinates: Coordinates, source_b_coordinates: Coordinates) -> Coordinates:
        sum_coordinates = source_a_coordinates + source_b_coordinates
        return Coordinates(sum_coordinates.y // 2, sum_coordinates.x // 2)


@dataclass
class PositionAbsolute:
    coordinates: Coordinates


Position = PositionFrom | PositionBetween | PositionAbsolute


def parse_line(line: str) -> Tuple[str, Position]:
    name, _, definition = line.partition(" ")
    if definition.startswith("is at"):
        y_raw, _, x_raw = definition.removeprefix("is at").strip().partition(",")
        return name, PositionAbsolute(Coordinates(int(y_raw), int(x_raw)))

    if definition.startswith("is between"):
        source_a, _ ,source_b = definition.removeprefix("is between").strip().partition(" and ")
        return name, PositionBetween(source_a, source_b)

    coordinates_raw, _, source = definition.removeprefix("is").strip().partition(" from ")
    y_raw, _, x_raw = coordinates_raw.strip().partition(",")
    return name, PositionFrom(source, Coordinates(int(y_raw), int(x_raw)))


def parse_lines(lines: List[str]) -> Dict[str, List[Position]]:
    parsed_lines: Dict[str, List[Position]] = defaultdict(list)
    for line in lines:
        name, position = parse_line(line)
        parsed_lines[name].append(position)
    return parsed_lines


def backtrack_to_absolute_coordinates(position: Position, positions: Dict[str, List[Position]]) -> Coordinates | None:
    if isinstance(position, PositionAbsolute):
        return position.coordinates

    if isinstance(position, PositionFrom):
        source_candidates = positions.get(position.source)
        if source_candidates is None:
            print(f"Found no source for: {position}")
            return None

        if len(source_candidates) > 1:
            print(f"Got source candidates for {position}: {source_candidates}")

        for source_candidate in source_candidates:
            source_position = backtrack_to_absolute_coordinates(source_candidate, positions)
            if source_position is not None:
                return position.resolve(source_position)

        return None

    if isinstance(position, PositionBetween):
        source_a_candidates = positions.get(position.source_a)
        source_b_candidates = positions.get(position.source_b)

        if source_a_candidates is None or source_b_candidates is None:
            print(f"Found no source for: {position}")
            return None

        source_a_positions = [
            backtrack_result
            for source_a_candidate in source_a_candidates 
            if (backtrack_result := backtrack_to_absolute_coordinates(source_a_candidate, positions)) is not None
        ]

        source_b_positions = [
            backtrack_result
            for source_b_candidate in source_b_candidates 
            if (backtrack_result := backtrack_to_absolute_coordinates(source_b_candidate, positions)) is not None
        ]

        if len(source_a_positions) > 1:
            print(f"Got source a positions for {position}: {source_a_positions}")

        if len(source_a_positions) > 1:
            print(f"Got source b positions for {position}: {source_b_positions}")

        if len(source_a_positions) == 0 or len(source_b_positions) == 0:
            print(f"Found no source for: {position}")
            return None

        return position.resolve(source_a_positions[0], source_b_positions[0])

def challenge_1(lines: List[str]):
    positions = parse_lines(lines)
    shovel = positions["SHOVEL"][0]
    result = backtrack_to_absolute_coordinates(shovel, positions)
    assert result is not None
    print(f"Result 1: {result.y},{result.x}")

def main():
    with open("input.txt", "r") as f:
        lines = [line.strip() for line in f.readlines()]
    challenge_1(lines)

if __name__ == "__main__":
    main()
