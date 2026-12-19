@tool
class_name BarnConfig
extends RefCounted
## Tuning for Tape 1, Barnaby's Bowling Barn. No power: the pressure is your hands.

const NIGHT_COUNT := 7 ## Night 7 is the one nobody survives.
const STORY_NIGHTS := 6 ## Tape 1 is complete after these.
const NIGHT_LENGTH_SEC := 540.0
const HOUR_LENGTH_SEC := 90.0
const MAX_LEVEL := 20
const NIGHT7_LEVEL := 25 ## Past the top of the scale: every chance succeeds, and the chances come faster.

## Camera rooms, in camera order 1 to 14 (blender/barn/alley_blockout.py).
const ROOMS := {
	"1": "Arcade",
	"2": "Ricky's Stage",
	"3": "Back of the Lanes",
	"4": "Over the Lanes",
	"5": "Break Room",
	"6": "Kitchen",
	"7": "Staff Hallway",
	"8": "Shoe & Ball Rental",
	"9": "Prize Counter",
	"10": "Pin Storage",
	"11": "Front of the Lanes",
	"12": "Maintenance",
	"13": "In Hatch",
	"14": "Office",
}
const DOOR := "DOOR" ## Outside the slab door.
const WINDOW := "R3" ## At the one-way glass; Ricky pecks from here, still on camera 9.
const INSIDE := "IN"
const STAGE := "STAGE" ## The main stage: Barnaby and Sally.
const PERCH := "PERCH" ## Ricky's own stage.
const KENNEL := "KENNEL" ## Hank's doghouse.
const TUNNEL := "H4" ## Under the floor, where Hank chews.

## Where each one walks, a step at a time (STOPS in blender/barn/alley_routes.py).
const PATHS := {
	"barnaby": [STAGE, "B1", "B2", "B3", "B4", "B5", DOOR],
	"sally": [STAGE, "S1", "S2", "S3", "S4", "S5", "S6", DOOR],
	"ricky": [PERCH, "R1", "R2", WINDOW],
	"hank": [KENNEL, "H1", "H2", "H3", TUNNEL],
}
## Where each one goes back to when you stop them.
const RETREAT := {"ricky": PERCH, "sally": STAGE, "hank": KENNEL, "barnaby": "B4"}
## The camera that shows each spot. DOOR and INSIDE are on none.
const SPOT_CAM := {
	STAGE: "4", PERCH: "2", KENNEL: "11",
	"B1": "3", "B2": "4", "B3": "8", "B4": "5", "B5": "12",
	"S1": "3", "S2": "1", "S3": "9", "S4": "6", "S5": "12", "S6": "7",
	"R1": "1", "R2": "9", "R3": "9",
	"H1": "10", "H2": "11", "H3": "13", "H4": "14",
}
## The fifth one, never named anywhere: nights 5 and 6 only. He lurks where a single camera can see him, creeps closer
## as your light finds him (the flashlight, or a camera's beam), then comes to the hall door or the window glass,
## where any light of yours brings him on until he has you. Keep your light off and he leaves.
const MOTH_FROM_NIGHT := 5
const MOTH_LURKS := ["5", "6", "9", "10", "12"] ## Camera numbers: each is a spot only that camera shows.
const MOTH_HALL := "hall" ## Outside the slab door, a step back from where Sally knocks.
const MOTH_WINDOW := "window" ## At the one-way glass, where Ricky pecks.
const MOTH_FIRST_SEC := 25.0 ## Before the first time he shows up.
const MOTH_AWAY_SEC := Vector2(18.0, 32.0) ## Between his visits.
const MOTH_LEAVE_SEC := 5.0 ## Lights off at the door or glass this long and he goes.
const MOTH_FADE_SEC := 2.5 ## How fast the pull he has built up dies away in the dark.
const WHISTLE_CAM := "13" ## The dog whistle works from the in hatch camera.

## The door falls slowly, about two seconds; the shutter and the hatch lid about one. They lift as before.
const DOOR_DROP_PER_SEC := 0.48
const DOOR_LIFT_PER_SEC := 0.7
const SHUTTER_DROP_PER_SEC := 1.0
const SHUTTER_LIFT_PER_SEC := 0.7
const CLOSED_AT := 0.95 ## A door or shutter this far down is shut.

const FREE_PECKS := 2 ## His first pecks of a night only tap: they do not count against the glass.
const PECKS_TO_SHATTER := 15
const CRACKS_FROM_PECK := 7
const RICKY_RETREAT_SEC := 2.0 ## Shutter held this long and he gives up.
const KNOCKS := 3
const KNOCK_GAP_SEC := 2.8 ## Long enough to drop the door between the second knock and the third.
## Sally's mood is never shown. It runs from 1 to 0 while she is off your cameras, and once it is gone she
## moves on one camera (and is content again until ignored there too). How long that takes, shortest and longest, on the first night and on the last:
const SALLY_MOOD_FIRST := Vector2(20.0, 30.0)
const SALLY_MOOD_LAST := Vector2(5.0, 8.0)
const SALLY_CHEER_SEC := 3.0 ## Watching her lifts it from empty to full in this long.
const SALLY_HALL := ["S6", DOOR] ## The hall outside your door: shutting it while she is here sends her home.
const SALLY_MOOD_SENT_HOME := 0.75
const HANK_BLACKOUT_SEC := 5.0 ## Chewing this long puts the lights out and keeps the door from closing, until he is sent home.
const HANK_CHEW_SEC := 30.0 ## Chewing time before the out hatch rattles, at level 0.
const LID_WINDOW_SEC := 2.5 ## Time to shut the out hatch lid.
const BARNABY_INSIDE_SEC := 20.0
const BARNABY_SHUT_LEAVE_SEC := 1.5 ## Shut the door on him and he stays this long at most.
const BARNABY_DOOR_WAIT_SEC := 3.5 ## At an open door he waits at least this long before stepping in.

## Seconds between each one's chances to step. Shorter than a first guess would be, because the paths are
## long: a whole walk from home takes about as long as it did with fewer stops.
const OPPORTUNITY_SEC := {"ricky": 3.4, "sally": 2.3, "hank": 1.4, "barnaby": 1.9}

## Starting levels at 12 AM, indexed by night - 1.
const LEVELS := [
	{"ricky": 1, "sally": 2, "hank": 0, "barnaby": 0},
	{"ricky": 2, "sally": 4, "hank": 0, "barnaby": 2},
	{"ricky": 4, "sally": 6, "hank": 5, "barnaby": 3},
	{"ricky": 6, "sally": 8, "hank": 8, "barnaby": 5},
	{"ricky": 9, "sally": 10, "hank": 10, "barnaby": 8},
	{"ricky": 15, "sally": 14, "hank": 13, "barnaby": 12},
	{"ricky": 25, "sally": 25, "hank": 25, "barnaby": 25},
]


## Seconds of your light on him, at his lurk spot, to bring him on to the door or the window; and without it.
static func moth_lit_secs(night: int) -> float:
	return 7.0 if night <= 5 else 4.5


static func moth_creep_secs(night: int) -> float:
	return 70.0 if night <= 5 else 45.0


## Seconds a flashlight left on, with him at the door or glass, takes to be the end of you. Aimed at him it is twice as fast.
static func moth_attack_secs(night: int) -> float:
	return 4.5 if night <= 5 else 3.2


static func level_for(who: String, night: int, hour: int) -> int:
	var base: int = LEVELS[night - 1][who]
	if who == "barnaby" or base == 0 or night > STORY_NIGHTS:
		return base
	return mini(base + clampi(hour - 1, 0, 3), MAX_LEVEL)


## Seconds between a character's chances: above level 20 they come that much faster.
static func opportunity_sec(who: String, level: int) -> float:
	return OPPORTUNITY_SEC[who] * float(MAX_LEVEL) / float(maxi(level, MAX_LEVEL))


## The shortest and longest an ignored Sally stays content on a night.
static func sally_mood_secs(night: int) -> Vector2:
	return SALLY_MOOD_FIRST.lerp(SALLY_MOOD_LAST, clampf((night - 1) / float(STORY_NIGHTS - 1), 0.0, 1.0))


## Seconds between pecks: slower early, faster late, and twice as slow as the first version of him.
static func peck_gap(level: int) -> float:
	return 2.0 * maxf(2.6 - 0.1 * level, 1.0)


static func chew_seconds(level: int) -> float:
	return maxf(HANK_CHEW_SEC - 1.0 * level, 12.0)
