"""Observation section for the Refinery model."""

CLASS_DEFINITIONS = """
// Class Declaration

abstract class Pose extends Coordinates {
    real dirX
    real dirY
}

class Lane extends Coordinates {
    Lane[0..1] forward
    Lane[0..1] right
    Lane[0..1] left
}

class Car extends Pose {
    Lane[1] on
    Coordinates[] observes
}
""".strip()


def build_observations_section() -> str:
    return CLASS_DEFINITIONS
