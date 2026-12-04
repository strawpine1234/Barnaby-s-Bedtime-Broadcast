class_name NightConfig
extends RefCounted
## All tuning data for the desk gameplay lives here.

const NIGHT_LENGTH_SEC := 540.0
const HOUR_LENGTH_SEC := 90.0
const NIGHT_COUNT := 6

## Nothing may visibly move for longer than this. Checked by the tests.
const MAX_MOTION_SEC := 0.95
const TWITCH_FRAMES := 8
const TWITCH_FPS := 12.0
const JUMPSCARE_FRAMES := 22
const JUMPSCARE_FPS := 24.0
## A visitor lit up in a doorway stares, then tips its head.
const TILT_FRAMES := 10
const TILT_FPS := 15.0
const TILT_WAIT_SEC := 0.45
const SIGNAL_LOSS_MIN_SEC := 1.5
const SIGNAL_LOSS_MAX_SEC := 3.0

## Chance, each time a hall camera is opened, that the show poster is another paper.
const POSTER_CAMS := ["4A", "4B", "7A"]
const POSTER_CHANCE := [0.01, 0.01, 0.01, 0.02, 0.02, 0.02]

const DRAIN_PER_BAR := 0.085 ## Percent per second for each usage bar (was 0.10, lowered 15%).
const DRAIN_PER_EXTRA_NIGHT := 0.0042 ## Passive drain added per night after the first (was 0.006, lowered 30%).

const MAX_LEVEL := 20
const OPPORTUNITY_SEC := {
	"odette": 4.9,
	"wallace": 5.1,
	"pippin": 5.0,
	"barnaby": 3.2,
}

## Starting levels at 12 AM, indexed by night - 1.
const LEVELS := [
	{"odette": 1, "wallace": 1, "pippin": 0, "barnaby": 0},
	{"odette": 3, "wallace": 3, "pippin": 2, "barnaby": 0},
	{"odette": 5, "wallace": 5, "pippin": 4, "barnaby": 2},
	{"odette": 8, "wallace": 7, "pippin": 7, "barnaby": 4},
	{"odette": 11, "wallace": 10, "pippin": 10, "barnaby": 7},
	{"odette": 15, "wallace": 14, "pippin": 14, "barnaby": 11},
]

## Chance per eligible camera raise.
const UNDERSTUDY_CHANCE := [0.0, 0.0, 0.01, 0.01, 0.02, 0.04]


static func level_for(who: String, night: int, hour: int) -> int:
	var base: int = LEVELS[night - 1][who]
	if who == "barnaby" or (who == "pippin" and night == 1):
		return base
	# +1 at 2, 3 and 4 AM.
	return mini(base + clampi(hour - 1, 0, 3), MAX_LEVEL)


static func drain_per_second(night: int, bars: int) -> float:
	return DRAIN_PER_BAR * bars + DRAIN_PER_EXTRA_NIGHT * (night - 1)


static func poster_chance(night: int) -> float:
	return 0.02 if night >= 4 else 0.01


## Seconds the player has to find Pippin: about 50 at low levels, 25 at 20.
static func pippin_search_time(level: int) -> float:
	return 50.0 - 1.25 * level


static func twitch_seconds() -> float:
	return TWITCH_FRAMES / TWITCH_FPS


static func tilt_seconds() -> float:
	return TILT_FRAMES / TILT_FPS


static func jumpscare_seconds() -> float:
	return JUMPSCARE_FRAMES / JUMPSCARE_FPS
