SCHEMA_CLASS_DECLARATIONS = """
// Model A: Junctions and roads are both nodes
// Roads connect to junctions through startsAt/endsAt relations.
// Road geometry is stored as an encoded x,y point list on the Road.

abstract class Coordinates {
    real x
    real y
}

class Junction extends Coordinates {
    int degree
    Road[] startsRoad opposite startsAt
    Road[] endsRoad opposite endsAt
}

class Road {
    string originalWayId
    string name
    string highway
    int lanes
    int maxspeed
    real length
    real rx
    real ry
    int pointCount
    string geometry
    Junction[1] startsAt opposite startsRoad
    Junction[1] endsAt opposite endsRoad
}

abstract class TrafficSign extends Coordinates {
    Road[1] on
}

class UTurnSign extends TrafficSign.
class PCrossingSign extends TrafficSign.
""".strip()


def build_schema_section() -> str:
    return SCHEMA_CLASS_DECLARATIONS
