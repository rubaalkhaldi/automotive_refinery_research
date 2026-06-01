"""Reusable Refinery math rules for the generated model."""

DECISION_RULES = """
// Decision Rules

decision rule cutHalfX1(p) <->
	Car(p),
	upperBound(x(p))-lowerBound(x(p))>=1.0,
	!hasSmallerIntervalX(p)
==>
	x(p):lowerBound(x(p))..
			(upperBound(x(p))-
			 lowerBound(x(p)))/2.0.

decision rule cutHalfY1(p) <->
	Car(p),
	upperBound(y(p))-lowerBound(y(p))>=1.0,
	!hasSmallerIntervalY(p)
==>
	y(p):lowerBound(y(p))..
			(upperBound(y(p))-
			 lowerBound(y(p)))/2.0.

decision rule cutHalfX2(p) <->
	Car(p),
	upperBound(x(p))-lowerBound(x(p))>=1.0,
	!hasSmallerIntervalX(p)
==>
	x(p):(upperBound(x(p))+
		  lowerBound(x(p)))/2.0 ..
		 upperBound(x(p)).

decision rule cutHalfY2(p) <->
	Car(p),
	upperBound(y(p))-lowerBound(y(p))>=1.0,
	!hasSmallerIntervalY(p)
==>
	y(p):(upperBound(y(p))+
		  lowerBound(y(p)))/2.0 ..
		 upperBound(y(p)).
""".strip()

PROPAGATION_RULES = """
// Propagation Rules

propagation rule carOnLaneBounds(c, l) <->
	Car(c),
	Lane(l),
	Car::on(c, l)
==>
	x(c):lowerBound(x(l))..upperBound(x(l)),
	y(c):lowerBound(y(l))..upperBound(y(l)).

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

propagation rule carIsTooFarLeft(c, l) <->
	Car(c),
	Lane(l),
	upperBound(y(c)) < lowerBound(y(l))
==>
	!Car::on(c, l).

propagation rule carIsTooFarForward(c, l) <->
	Car(c),
	Lane(l),
	lowerBound(x(c)) > upperBound(x(l))
==>
	!Car::on(c, l).

propagation rule carIsTooFarBehind(c, l) <->
	Car(c),
	Lane(l),
	upperBound(x(c)) < lowerBound(x(l))
==>
	!Car::on(c, l).

propagation rule carIsTooFarRight(c, l) <->
	Car(c),
	Lane(l),
	lowerBound(y(c)) > upperBound(y(l))
==>
	!Car::on(c, l).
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

error pred collisionDetected(c1, c2, l) <->
    // 1.0 is the placeholder for the actual error
	Car(c1),
	Car(c2),
	c1 != c2,
	Lane(l),
	Car::on(c1, l),
	Car::on(c2, l),
    (x(c1) - x(c2)) * (x(c1) - x(c2)) < 1.0 && (y(c1) - y(c2)) * (y(c1) - y(c2)) < 1.0.

error pred cannotObserveItself(c) <->
	Car(c),
	observes(c, c).

error pred cannotObserveBehind(obs, target) <->
	// Dot product is less or equal to 0
	Car(obs),
	Coordinates(target),
	observes(obs, target),
	((x(target)-x(obs)) * dirX(obs) + (y(target) - y(obs)) * dirY(obs)) <= 0.0.


error pred cannotObserveTooFarLeft(obs, target) <->
    // Cross Product >= Dot Product
	Car(obs),
	Coordinates(target),
	observes(obs, target),
    ((y(target) - y(obs)) * dirX(obs) - (x(target) - x(obs)) * dirY(obs)) >=
	((x(target) - x(obs)) * dirX(obs) + (y(target) - y(obs)) * dirY(obs)).

error pred cannotObserveTooFarRight(obs, target) <->
	// Cross Product <= -(Dot Product)
	Car(obs),
	Coordinates(target),
	observes(obs, target),
	((y(target) - y(obs)) * dirX(obs) - (x(target) - x(obs)) * dirY(obs)) <=
	-((x(target) - x(obs)) * dirX(obs) + (y(target) - y(obs)) * dirY(obs)).

error pred cannotObserveTooFar(obs, target) <->
	// Max distance of observance is 100 units
	Car(obs),
	Coordinates(target),
	observes(obs, target),
	((x(target) - x(obs)) * (x(target) - x(obs)) +
	 (y(target) - y(obs)) * (y(target) - y(obs))) > 10000.0.

error pred directionMagnitudeTooSmall(p) <->
	Pose(p),
	dirX(p) * dirX(p) + dirY(p) * dirY(p) < 0.999.

error pred directionMagnitudeTooLarge(p) <->
	Pose(p),
	dirX(p) * dirX(p) + dirY(p) * dirY(p) > 1.001.

error pred diffKindOfSign(x, y, r) <->
    TrafficSign::on(x, r),
    TrafficSign::on(y, r),
    UTurnSign(x),
    PCrossingSign(y).
""".strip()

CONCRETIZATION_RULES = """
// Concretization Rules

concretization rule setExactX(p) <->
	Car(p)
==>
	x(p):(lowerBound(x(p)) + upperBound(x(p))) / 2.0.

concretization rule setExactY(p) <->
	Car(p)
==>
	y(p):(lowerBound(y(p)) + upperBound(y(p))) / 2.0.
""".strip()

SHADOW_PREDICATES = """
// Shadow Pred

shadow pred hasSmallerIntervalX(c) <->
	Car(c),
	Car(other),
	c != other,
	(upperBound(x(other)) - lowerBound(x(other))) > (upperBound(x(c)) - lowerBound(x(c))).

shadow pred hasSmallerIntervalY(c) <->
	Car(c),
	Car(other),
	c != other,
	(upperBound(y(other)) - lowerBound(y(other))) > (upperBound(y(c)) - lowerBound(y(c))).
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
