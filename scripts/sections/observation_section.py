"""Observation section for the Refinery model."""

CLASS_DEFINITIONS = """
// Class Declaration

abstract class RelevantCoordinates extends Coordinates.

abstract class RelevantPose extends RelevantCoordinates {
    real dirX
    real dirY
}

abstract class RelevantObservance extends RelevantPose {
    Coordinates[] observes
}

class Lane extends Coordinates {
    Lane[0..1] forward
    Lane[0..1] right
    Lane[0..1] left
}

class Car extends Coordinates {
    Lane[1] on
}

class EGO extends RelevantObservance {
    Lane[1] on
}

atom ego.
""".strip()


def build_observations_section() -> str:
    return CLASS_DEFINITIONS
