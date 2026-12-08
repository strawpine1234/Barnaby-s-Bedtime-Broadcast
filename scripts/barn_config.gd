class_name BarnConfig
extends RefCounted
## Tuning for Tape 1, Barnaby's Bowling Barn. No power: the pressure is your hands.

const NIGHT_COUNT := 6
const NIGHT_LENGTH_SEC := 540.0
const HOUR_LENGTH_SEC := 90.0
const MAX_LEVEL := 20

## Camera rooms, in camera order 1 to 10.
const ROOMS := {
	"1": "Barn Stage",
	"2": "Welcome Porch",
	"3": "Shoe Counter",
	"4": "Main Concourse",
	"5": "Snack Bar",
	"6": "Party Corral",
	"7": "Arcade Loft",
	"8": "West Lanes",
	"9": "East Lanes",
	"10": "Pinsetter Pit",
}
## Which rooms touch which, for the minimap and for the walkers.
const LINKS := [
	["1", "5"], ["1", "6"], ["6", "7"], ["5", "4"], ["7", "4"], ["2", "3"], ["3", "4"],
	["4", "8"], ["4", "9"], ["8", "10"], ["9", "10"],
]
const DOOR := "DOOR" ## Outside the central door.
const WINDOW := "WINDOW" ## On the ledge of the left window.
const INSIDE := "IN"

## The door drops fast and lifts slowly; the shutter the same.
const DOOR_DROP_PER_SEC := 4.0
const DOOR_LIFT_PER_SEC := 0.7
const SHUTTER_DROP_PER_SEC := 4.0
const SHUTTER_LIFT_PER_SEC := 0.7
const CLOSED_AT := 0.95 ## A door or shutter this far down is shut.

const PECKS_TO_SHATTER := 15
const CRACKS_FROM_PECK := 7
const RICKY_RETREAT_SEC := 2.0 ## Shutter held this long and he gives up.
const KNOCKS := 3
const KNOCK_GAP_SEC := 1.8
const SALLY_PATIENCE_SEC := 12.0 ## A door shut too early only buys this long.
const SALLY_LEAVE_SEC := 3.0
const HANK_CHEW_SEC := 30.0 ## Chewing time before the chute rumbles, at level 0.
const CHUTE_WINDOW_SEC := 2.0
const BARNABY_INSIDE_SEC := 20.0

const OPPORTUNITY_SEC := {"ricky": 5.0, "sally": 5.2, "hank": 5.5, "barnaby": 3.2}

## Starting levels at 12 AM, indexed by night - 1.
const LEVELS := [
	{"ricky": 2, "sally": 2, "hank": 0, "barnaby": 0},
	{"ricky": 4, "sally": 4, "hank": 3, "barnaby": 0},
	{"ricky": 6, "sally": 6, "hank": 5, "barnaby": 3},
	{"ricky": 8, "sally": 8, "hank": 8, "barnaby": 5},
	{"ricky": 11, "sally": 10, "hank": 10, "barnaby": 8},
	{"ricky": 15, "sally": 14, "hank": 13, "barnaby": 12},
]


static func level_for(who: String, night: int, hour: int) -> int:
	var base: int = LEVELS[night - 1][who]
	if who == "barnaby" or base == 0:
		return base
	return mini(base + clampi(hour - 1, 0, 3), MAX_LEVEL)


## Seconds between pecks: slower early, faster late.
static func peck_gap(level: int) -> float:
	return maxf(2.6 - 0.1 * level, 1.0)


static func chew_seconds(level: int) -> float:
	return maxf(HANK_CHEW_SEC - 1.0 * level, 12.0)
