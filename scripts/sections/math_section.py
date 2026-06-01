"""Reusable Refinery math rules for the generated model."""

DECISION_RULES = """
// Decision Rules

decision rule cutHalfX1(p) <->
	RelevantCoordinates(p),
	upperBound(x(p))-lowerBound(x(p))>=1.0,
	!hasSmallerIntervalX(p)
==>
	x(p):lowerBound(x(p))..
			(upperBound(x(p))-
			 lowerBound(x(p)))/2.0.

decision rule cutHalfY1(p) <->
	RelevantCoordinates(p),
	upperBound(y(p))-lowerBound(y(p))>=1.0,
	!hasSmallerIntervalY(p)
==>
	y(p):lowerBound(y(p))..
			(upperBound(y(p))-
			 lowerBound(y(p)))/2.0.

decision rule cutHalfX2(p) <->
	RelevantCoordinates(p),
	upperBound(x(p))-lowerBound(x(p))>=1.0,
	!hasSmallerIntervalX(p)
==>
	x(p):(upperBound(x(p))+
		  lowerBound(x(p)))/2.0 ..
		 upperBound(x(p)).

decision rule cutHalfY2(p) <->
	RelevantCoordinates(p),
	upperBound(y(p))-lowerBound(y(p))>=1.0,
	!hasSmallerIntervalY(p)
==>
	y(p):(upperBound(y(p))+
		  lowerBound(y(p)))/2.0 ..
		 upperBound(y(p)).
""".strip()

PROPAGATION_RULES = """
// Propagation Rules

propagation rule carOnLaneBounds(l) <->
	EGO(ego),
	Lane(l),
	EGO::on(ego, l)
==>
	x(ego):lowerBound(x(l))..upperBound(x(l)),
	y(ego):lowerBound(y(l))..upperBound(y(l)).

//propagation rule matchLaneDirection(c, l) <->
//	Car(c),
//	Lane(l),
//	Car::on(c, l)
//==>
//	dirX(c): lowerBound(dirX(l)) .. upperBound(dirX(l)),
//	dirY(c): lowerBound(dirY(l)) .. upperBound(dirY(l)).

//propagation rule positionTrafficSign(ts, l) <->
//	TrafficSign(ts),
//	Lane(l),
//	TrafficSign::on(ts, l)
//==>
//	x(ts): upperBound(x(l)) .. upperBound(x(l)) + 1.0,
//	y(ts): lowerBound(y(l)) .. upperBound(y(l)).

// propagation rule positionCrosswalk(cw, l) <->
//	Crosswalk(cw),
//	Lane(l),
//	spans(cw, l)
//==>
//	x(cw): upperBound(x(l)) - 2.0 .. upperBound(x(l)),
//	y(cw): lowerBound(y(l)) .. upperBound(y(l)).

propagation rule carIsTooFarLeft(l) <->
    EGO(ego),
	Lane(l),
	upperBound(y(ego)) < lowerBound(y(l))
==>
	!EGO::on(ego, l).

propagation rule carIsTooFarForward(l) <->
	EGO(ego),
	Lane(l),
	lowerBound(x(ego)) > upperBound(x(l))
==>
	!EGO::on(ego, l).

propagation rule carIsTooFarBehind(l) <->
	EGO(ego),
	Lane(l),
	upperBound(x(ego)) < lowerBound(x(l))
==>
	!EGO::on(ego, l).

propagation rule carIsTooFarRight(l) <->
	EGO(ego),
	Lane(l),
	lowerBound(y(ego)) > upperBound(y(l))
==>
	!EGO::on(ego, l).
""".strip()

ERROR_RULES = """
// Errors

//error pred invalidCrosswalkSpan(cw, l1, l2) <->
//	Crosswalk(cw),
//	Lane(l1),
//	Lane(l2),
//	l1 != l2,
//	spans(cw, l1),
//	spans(cw, l2),
//	!right(l1, l2),
//	!right(l2, l1).

error pred collisionDetected(c, l) <->
    // 1.0 is the placeholder for the actual error
	EGO(ego),
	Car(c),
	Lane(l),
	EGO::on(ego, l),
	Car::on(c, l),
    (x(ego) - x(c)) * (x(ego) - x(c)) < 1.0 && (y(ego) - y(c)) * (y(ego) - y(c)) < 1.0.

error pred cannotObserveItself() <->
	EGO(ego),
	observes(ego, ego).

error pred cannotObserveBehind(target) <->
	// Dot product is less or equal to 0
	EGO(ego),
	Coordinates(target),
	observes(ego, target),
	((x(target) - x(ego)) * dirX(ego) + (y(target) - y(ego)) * dirY(ego)) <= 0.0.


error pred cannotObserveTooFarLeft(target) <->
    // Cross Product >= Dot Product
	EGO(ego),
	Coordinates(target),
	observes(ego, target),
    ((y(target) - y(ego)) * dirX(ego) - (x(target) - x(ego)) * dirY(ego)) >=
	((x(target) - x(ego)) * dirX(ego) + (y(target) - y(ego)) * dirY(ego)).

error pred cannotObserveTooFarRight(target) <->
	// Cross Product <= -(Dot Product)
	EGO(ego),
	Coordinates(target),
	observes(ego, target),
	((y(target) - y(ego)) * dirX(ego) - (x(target) - x(ego)) * dirY(ego)) <=
	-((x(target) - x(ego)) * dirX(ego) + (y(target) - y(ego)) * dirY(ego)).

error pred cannotObserveTooFar(target) <->
	// Max distance of observance is 100 units
	EGO(ego),
	Coordinates(target),
	observes(ego, target),
	((x(target) - x(ego)) * (x(target) - x(ego)) +
	 (y(target) - y(ego)) * (y(target) - y(ego))) > 10000.0.

error pred directionMagnitudeTooSmall(p) <->
	RelevantPose(p),
	dirX(p) * dirX(p) + dirY(p) * dirY(p) < 0.999.

error pred directionMagnitudeTooLarge(p) <->
	RelevantPose(p),
	dirX(p) * dirX(p) + dirY(p) * dirY(p) > 1.001.

error pred diffKindOfSign(x, y, r) <->
    TrafficSign::on(x, r),
    TrafficSign::on(y, r),
    UTurnSign(x),
    PCrossingSign(y).
""".strip()

CONCRETIZATION_RULES = """
// Concretization Rules

concretization rule setExactX(rc) <->
	RelevantCoordinates(rc)
==>
	x(rc):(lowerBound(x(rc)) + upperBound(x(rc))) / 2.0.

concretization rule setExactY(rc) <->
	RelevantCoordinates(rc)
==>
	y(rc):(lowerBound(y(rc)) + upperBound(y(rc))) / 2.0.
""".strip()

SHADOW_PREDICATES = """
// Shadow Pred

shadow pred hasSmallerIntervalX(rc) <->
	RelevantCoordinates(rc),
	RelevantCoordinates(c),
    rc != c,
	(upperBound(x(c)) - lowerBound(x(c))) > (upperBound(x(rc)) - lowerBound(x(rc))).

shadow pred hasSmallerIntervalY(rc) <->
	RelevantCoordinates(rc),
	RelevantCoordinates(c),
    rc != c,
	(upperBound(y(c)) - lowerBound(y(c))) > (upperBound(y(rc)) - lowerBound(y(rc))).
""".strip()

MATH_SECTION_PARTS = [
    DECISION_RULES,
    PROPAGATION_RULES,
    ERROR_RULES,
    CONCRETIZATION_RULES,
    SHADOW_PREDICATES,
]


def build_math_section() -> str:
    return "\n\n".join(MATH_SECTION_PARTS)
