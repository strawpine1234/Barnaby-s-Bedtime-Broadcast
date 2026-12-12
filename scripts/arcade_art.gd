class_name ArcadeArt
extends RefCounted
## The pixel sprites of the four cabinets. Each is rows of letters (see PALETTE, "." is clear), turned into a
## texture once. Draw them with nearest filtering and they stay crisp at any scale.

const PALETTE := {
	"k": Color(0.05, 0.05, 0.12), "w": Color(1.0, 1.0, 1.0), "l": Color(0.78, 0.8, 0.86),
	"s": Color(0.5, 0.53, 0.6), "S": Color(0.27, 0.29, 0.36),
	"r": Color(0.92, 0.22, 0.2), "R": Color(0.55, 0.1, 0.12), "o": Color(1.0, 0.6, 0.15),
	"y": Color(1.0, 0.88, 0.3), "Y": Color(0.8, 0.58, 0.12),
	"g": Color(0.35, 0.85, 0.4), "G": Color(0.12, 0.5, 0.25), "b": Color(0.3, 0.55, 1.0), "B": Color(0.12, 0.24, 0.6),
	"c": Color(0.5, 0.95, 0.98), "p": Color(0.72, 0.42, 0.95), "P": Color(0.4, 0.2, 0.6),
	"n": Color(0.62, 0.42, 0.24), "N": Color(0.34, 0.2, 0.11), "t": Color(0.93, 0.8, 0.6), "m": Color(1.0, 0.55, 0.75),
}

static var _cache := {}


static func tex(sprite: String) -> ImageTexture:
	if not _cache.has(sprite):
		var rows: Array = _defs()[sprite]
		var wide := 0
		for row: String in rows:
			wide = maxi(wide, row.length())
		var img := Image.create(wide, rows.size(), false, Image.FORMAT_RGBA8)
		for y in rows.size():
			var row: String = rows[y]
			for x in row.length():
				var ch := row[x]
				if ch != ".":
					img.set_pixel(x, y, PALETTE[ch])
		_cache[sprite] = ImageTexture.create_from_image(img)
	return _cache[sprite]


static func _defs() -> Dictionary:
	return {
		# --- Star Ranch ---
		"ship": [
			".......y.......", ".......y.......", "......yly......", "......yly......", ".....yyyyy.....",
			"..y..yyryy..y..", "..yy.yyryy.yy..", ".yyyyyyyyyyyyy.", "yyyyyyyyyyyyyyy", "yoyyyyyyyyyyyoy",
			"yo.yyyyyyyyy.oy", ".....o.....o...",
		],
		"enemyA0": [
			"..g......g..", "...g....g...", "..gggggggg..", ".ggwkggwkgg.", "gggggggggggg", "g.gggggggg.g",
			"g.g......g.g", "...gg..gg...",
		],
		"enemyA1": [
			"..g......g..", "...g....g...", "..gggggggg..", ".ggwkggwkgg.", "gggggggggggg", "..gggggggg..",
			".g.g....g.g.", "g.g......g.g",
		],
		"enemyB0": [
			"...b....b...", "....b..b....", "...bbbbbb...", "..bwkbbwkb..", ".bbbbbbbbbb.", ".b.bbbbbb.b.",
			".b.b....b.b.", "...bb..bb...",
		],
		"enemyB1": [
			"...b....b...", "....b..b....", "...bbbbbb...", "..bwkbbwkb..", ".bbbbbbbbbb.", "bb.bbbbbb.bb",
			"b..b....b..b", "..bb....bb..",
		],
		"enemyC0": [
			"....pppp....", "..pppppppp..", ".pppppppppp.", ".pwkppppwkp.", ".pppppppppp.", "..p.pppp.p..",
			".p..p..p..p.",
		],
		"enemyC1": [
			"....pppp....", "..pppppppp..", ".pppppppppp.", ".pwkppppwkp.", ".pppppppppp.", "..p.pppp.p..",
			"..pp....pp..",
		],
		"ufo": [
			"......cccc......", "....cccccccc....", "..ssssssssssss..", ".sslsslsslsslss.", "ssssssssssssssss",
			".kk..kk..kk..kk.", "..y..y....y..y..",
		],
		"heart": [
			".rr...rr.", "rwrrrrrrr", "rrrrrrrrr", "rrrrrrrrr", ".rrrrrrr.", "..rrrrr..", "...rrr...", "....r....",
		],
		"shot_p": [".y.", "yyy", "ywy", "ywy", "yyy", ".y."],
		"shot_e": [".o.", "oo.", ".o.", ".oo", ".o.", "oo.", ".o."],
		# --- Cactus Hop ---
		"goat_run0": [
			"..........n.n...", "..........nnn...", ".........wwwww..", "........wwkwwww.", "..wwwwwwwwwwwwtt",
			".wwwwwwwwwwwww..", "wwwwwwwwwwwwlw..", "wwwwwwwwwwwll...", ".wwwwwwwwwwl....", "..wwwwwwwwll....",
			"..w..w....w..w..", "..w..w....w..w..", ".w....w..w....w.", ".N....N..N....N.",
		],
		"goat_run1": [
			"..........n.n...", "..........nnn...", ".........wwwww..", "........wwkwwww.", "..wwwwwwwwwwwwtt",
			".wwwwwwwwwwwww..", "wwwwwwwwwwwwlw..", "wwwwwwwwwwwll...", ".wwwwwwwwwwl....", "..wwwwwwwwll....",
			"..w..w....w..w..", "...w.w....w.w...", "...w..w..w..w...", "...N..N..N..N...",
		],
		"goat_jump": [
			"..........n.n...", "..........nnn...", ".........wwwww..", "........wwkwwww.", "..wwwwwwwwwwwwtt",
			".wwwwwwwwwwwww..", "wwwwwwwwwwwwlw..", "wwwwwwwwwwwll...", ".wwwwwwwwwwl....", "..wwwwwwwwll....",
			"..ww..ww.ww.ww..", "...N..N..N..N...",
		],
		"goat_duck": [
			"........n.n.....", "........wwwwww..", "......wwwwkwwwtt", "..wwwwwwwwwwwww.", "wwwwwwwwwwwwwl..",
			"wwwwwwwwwwwwl...", ".wwwwwwwwwwll...", "..w.w.....w.w...", "..N.N.....N.N...",
		],
		"cactus_s": [
			"....g....", "...ggG...", "...ggG...", "g..ggG...", "g..ggG..g", "gg.ggG.gg", ".ggggggG.", "...ggG...",
			"...ggG...", "...ggG...", "...ggG...", "...ggG...", "...ggG...", "..gggGG..", ".ggggGGG.",
		],
		"cactus_b": [
			"....ggG....", "....ggG....", "..g.ggG....", "..g.ggG.g..", "..g.ggG.g..", "..gggggGGg.", "...gggG.g..",
			"....ggG.g..", "....ggGgg..", "....ggGG...", "....ggG....", "....ggG....", "....ggG....", "....ggG....",
			"....ggG....", "....ggG....", "....ggG....", "...gggGG...", "..ggggGGG..", ".gggggGGGG.",
		],
		"vulture0": [
			"nn............nn", ".nnn........nnn.", "..nnnnNNNNnnnn..", "...yrNNNNNNNn...", "..yy.NNNNNNN....",
			"......NN.NN.....",
		],
		"vulture1": [
			"................", "................", "....nNNNNNNn....", "..nnyrNNNNNNnn..", ".nnn.NNNNNN.nnn.",
			"nn...NN.NN...nn.",
		],
		"tumble": [
			"...nnnn...", "..nNnnNn..", ".nn.nN.nn.", "nNn.nn.nNn", "nnnNnnNnnn", "nNnnNnnnNn", ".nn.nN.nn.",
			"nNnnnnnnNn", "..nNnnNn..", "...nnnn...",
		],
		"coin0": [
			"..yyyy..", ".ywyyyY.", "yywyyyYy", "yyyyyyYy", "yyyyyyYy", "yyyyyYYy", ".yYYYYY.", "..yyyy..",
		],
		"coin1": [".yy.", "yyYy", "yyYy", "yyYy", "yyYy", "yyYy", "yyYy", ".yy."],
		# --- Moon Trucker ---
		"truck": [
			"..rrrrrrrrrr..", ".rrrrrrrrrrrr.", "krrrrrrrrrrrrk", "kRccccccccccRk", "kRccccccccccRk",
			"krrrrrrrrrrrrk", "krrrrrrrrrrrrk", ".RRRRRRRRRRRR.", ".ssssssssssss.", "kSlsslsslsslSk",
			"kSsssssssssSSk", "kSlsslsslsslSk", "kSsssssssssSSk", "kSlsslsslsslSk", "kSsssssssssSSk",
			"ksSSSSSSSSSSsk", ".ssssssssssss.", "kRRRRRRRRRRRRk", "kRRRRRRRRRRRRk", ".rrrrrrrrrrrr.",
			".rrrrrrrrrrrr.", "..yyy....yyy..",
		],
		"rock": [
			"....ssssss......", "..sslllllsss....", ".sllllllsssss...", "sllllllsssssSs..", "sllllssssssSSs..",
			"ssllsssssssSSS..", ".sssssssssSSSS..", "..sssssSSSSSS...", "....SSSSSSS.....",
		],
		"crate": [
			"NNNNNNNNNNNN", "NnnnnnnnnnnN", "NnNnnnnnnNnN", "NnnNnnnnNnnN", "NnnnNnnNnnnN", "NnnnnNNnnnnN",
			"NnnnnNNnnnnN", "NnnnNnnNnnnN", "NnnNnnnnNnnN", "NnNnnnnnnNnN", "NnnnnnnnnnnN", "NNNNNNNNNNNN",
		],
		"fuel": [
			"...yy...", "..yyyy..", "bbbbbbbb", "bwwbbbbb", "bwbbbbbb", "bbbbyybb", "bbbbybbb", "bbbyyybb", "bbbbbbbb",
			"BBBBBBBB",
		],
	}
