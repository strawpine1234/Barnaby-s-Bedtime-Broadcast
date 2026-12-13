class_name ObjectiveData
extends RefCounted
## The building, the six after-hours jobs and the hidden memos.

const START := "B"
const LINKS := {
	"1A": ["1B"], "1B": ["1A", "5", "6", "4A", "7A"], "5": ["1B"], "6": ["1B", "P"], "P": ["6"],
	"4A": ["1B", "3", "2", "4B"], "3": ["4A"], "2": ["4A"], "4B": ["4A", "B"],
	"B": ["4B", "7B"], "7B": ["B", "7A"], "7A": ["7B", "1B", "G"], "G": ["7A"],
}
const NAMES := {
	"1A": "Bedroom Stage", "1B": "Studio Floor", "2": "Prop Store", "3": "Playroom Set",
	"4A": "West Hall", "4B": "West Corner", "5": "Wardrobe", "6": "Supper Set",
	"7A": "East Hall", "7B": "East Corner", "P": "Pantry", "G": "Generator Room", "B": "Control Booth",
}
const HIDES := {
	"1A": "under the bed", "1B": "behind the curtain", "2": "behind the crates", "3": "in the ball pit",
	"4A": "in the locker", "5": "among the costumes", "6": "under the prep table",
	"7A": "in the locker", "G": "behind the generator", "B": "under the desk",
}
## How many costume forms belong in each room (objectives 4 and 6).
const FORMS := {"1A": 1, "1B": 2, "2": 2, "3": 1, "4A": 1, "5": 2, "6": 1, "7A": 1, "P": 1, "G": 1}
const ITEM_SLOTS := 3
const KEYS := ["red", "blue", "yellow"]

const JOBS := [
	{"title": "Stock the Pantry", "hunters": ["wallace"], "kind": "crate", "count": 3, "from": ["2"],
		"to": "P", "one_at_a_time": true, "verb": "Shelve the crate", "time_limit": 360.0,
		"brief": "Carry 3 crates from the Prop Store to the Pantry, one at a time, before the lights come back on.",
		"tip": "Wallace follows noise. Hold Shift to walk quietly. If he finds you, hide or creep away: never run."},
	{"title": "Restore the Generator", "hunters": ["odette"], "kind": "fuse", "count": 3, "to": "G",
		"brief": "Find 3 fuses, then fit them in the order on the Supper Set wall chart.",
		"tip": "Odette rests on the Bedroom Stage, then runs at you. Right click to flash her."},
	{"title": "Tidy the Playroom", "hunters": ["pippin"], "kind": "toy", "count": 4, "to": "3",
		"one_at_a_time": true, "verb": "Put the toy away",
		"brief": "Return 4 lost toys to the toy chest on the Playroom Set.",
		"tip": "Each toy starts Pippin counting, faster every time, and he cheats. He wrecks where you hid. Right click to flash him off doorways."},
	{"title": "Collect the Lost Tapes", "hunters": ["understudy"], "kind": "tape", "count": 6, "to": "B",
		"verb": "Lock the tapes away",
		"brief": "Find 6 lost tapes and bring them to the Control Booth.",
		"tip": "Count the costume forms against the room's tag. One too many? Touch nothing and leave."},
	{"title": "Silence the Bell", "hunters": ["barnaby", "wallace"], "kind": "clapper", "count": 1,
		"from": ["1A"], "to": "B", "verb": "Lock the clapper in the drawer",
		"brief": "Find a wrench, unbolt the bell's clapper on the Bedroom Stage, and bring it to the Control Booth.",
		"tip": "Barnaby wanders, ringing his bell in each new room. Share a room with him and he charges; get out, or hide before he walks in. Wallace still follows noise."},
	{"title": "End the Broadcast", "hunters": [], "kind": "page", "count": 3, "to": "G",
		"brief": "Find 3 pages of the final script, then shut down the transmitter in the Generator Room.",
		"tip": "They are all awake, two at a time. Everything you learned still works."},
]
## Who is awake in objective 6, in turn.
const PAIRS := [["wallace", "odette"], ["pippin", "barnaby"], ["understudy", "wallace"],
		["odette", "barnaby"], ["pippin", "understudy"]]
const PAIR_SEC := 45.0

const MEMOS := [
	"To: all floor staff. The hosts stay switched on overnight from now on. Restarting them costs us a morning and I don't care what the maintenance workers say about \"wear and tear\". Nobody is to be on the floor alone with them... just in case...",
	"Maintenance log. The owl is scared of the light again. Might be the optical sensors. Why the hell does the owl need to be like a real owl? None of these dumb kids care. I was told the hosts are 'only being friendly' and to stop writing things down. Hypocrites.",
	"Audience list: final taping. (Five blurred names are underlined in red pencil. Someone has written: say they went home early.)",
	"Tapes of the final taping are to be collected and wiped AT ALL COSTS. (At all costs is underlined three times in red.) If the police ask, we never record rehearsals. Refusal means termination and barring from any of Barnaby's establishments.",
	"They went in for a \"zero day flaw\" but no one was told what it was. They weren't in the workshop... We knew, and we left them running. Jesus Christ, we knew...",
	"(Statement, signed by the station manager.) 'I had no idea the hosts were unsafe. I kept the show on the air.' Dated the week the studio closed.",
]


## The sticky note on the booth desk when each after-hours job begins: it names that job. Written to
## the guard, in the supervisor's voice: no controls, no hints about how to play.
const AFTER_NIGHT_NOTES := {
	1: "Three crates are still sitting in the Prop Store. Now that the broadcast is over, carry them to the Pantry and shelve them, before the lights come back up. Wallace hears everything, so tread softly.",
	2: "The generator keeps tripping. Now that the broadcast is over, you have to find three fuses and fit them in the order on the chart on the Supper Set wall. Odette sleeps on the Bedroom Stage, and she does not like to be woken.",
	3: "The toys are scattered all over the building again. Now that the broadcast is over, carry four of them back to the toy chest on the Playroom Set. Do not play with Pippin while you do it.",
	4: "Six of the final taping's tapes are still lying around the building. Now that the broadcast is over, find all six and lock them in the Control Booth. If a room looks wrong, leave it alone and walk out.",
	5: "The bell on the Bedroom Stage rings all night and none of the hosts will stop it. Now that the broadcast is over, find a wrench, unbolt the clapper and lock it in the drawer in the Control Booth. Barnaby does not like anyone near it.",
	6: "This is the last one. Now that the broadcast is over, three pages of the final script are hidden in the building. Find them, then shut down the transmitter in the Generator Room. Everyone will be awake. Good luck.",
}


static func job(number: int) -> Dictionary:
	return JOBS[number - 1]


## Next room on the shortest way from one room to another.
static func step_toward(from: String, to: String) -> String:
	if from == to:
		return from
	var back := {to: to}
	var queue := [to]
	while not queue.is_empty():
		var room: String = queue.pop_front()
		for next: String in LINKS[room]:
			if not back.has(next):
				back[next] = room
				queue.append(next)
	return back[from]


static func distance(from: String, to: String) -> int:
	var steps := 0
	while from != to:
		from = step_toward(from, to)
		steps += 1
	return steps
