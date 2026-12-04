shader_type spatial;
// The floors, walls and ceilings of the 3D jobs: brick, block, plaster, tiles, boards and so on,
// drawn from the world position so every surface keeps its scale, with relief for the flashlight.
// Looks (look): 0 plaster, 1 painted, 2 brick, 3 block, 4 wallpaper, 5 studio, 6 panel, 7 ceiling,
// 8 concrete, 9 lino, 10 boards, 11 carpet, 12 playmat, 13 studio_floor.

uniform vec3 base_color = vec3(0.2); // Linear.
uniform int look = 0;
uniform sampler2D fine_tex : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D blot_tex : hint_default_white, repeat_enable, filter_linear_mipmap;
uniform sampler2D cells_tex : hint_default_black, repeat_enable, filter_linear_mipmap_anisotropic;

varying vec3 world_pos;
varying vec3 world_normal;

void vertex() {
	world_pos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

float fine(vec2 uv, float s) { return texture(fine_tex, uv * s).r; }
float blot(vec2 uv, float s) { return texture(blot_tex, uv * s).r; }
float cells(vec2 uv, float s) { return texture(cells_tex, uv * s).r; }

// Distance from the edge of a cell of a grid, in metres, and the cell's id.
vec3 grid(vec2 uv, vec2 size, float offset) {
	vec2 g = uv / size;
	float row = floor(g.y);
	g.x += mod(row, 2.0) * offset;
	vec2 f = fract(g);
	vec2 id = vec2(floor(g.x), row);
	float e = min(min(f.x, 1.0 - f.x) * size.x, min(f.y, 1.0 - f.y) * size.y);
	return vec3(e, id);
}

// Cracks: thin, only in some places.
float crack(vec2 uv, float s, float amount) {
	float c = cells(uv, s);
	float where = smoothstep(0.62 - amount * 0.3, 0.78 - amount * 0.3, blot(uv, s * 0.25));
	return smoothstep(0.86, 0.95, c) * where;
}

// The surface at a point: colour (rgb) and height in metres (a); roughness out.
vec4 surf(vec2 uv, float y, float w, out float rough) {
	vec3 col = base_color;
	float h = 0.0;
	rough = 0.85;
	float f1 = fine(uv, 0.7);
	float f2 = fine(uv, 3.1);
	float f3 = fine(uv, 11.0);
	if (look == 0 || look == 1) { // Plaster, and painted plaster that peels.
		h = (f1 * 0.6 + f2 * 0.3 + f3 * 0.1) * 0.0012;
		col *= 0.88 + 0.24 * f1;
		float k = crack(uv, 0.45, 0.5);
		if (look == 1) {
			float peel = smoothstep(0.75, 0.77, blot(uv, 1.4) + (f2 - 0.5) * 0.18) * smoothstep(0.45, 0.6, blot(uv + 5.3, 0.3));
			col = mix(col * 1.1, col * vec3(0.7, 0.66, 0.56), peel);
			h += (1.0 - peel) * 0.0006;
			rough = mix(0.6, 0.9, peel);
		}
		col *= 1.0 - 0.6 * k;
		h -= k * 0.001;
	} else if (look == 2) { // Brick.
		vec3 g = grid(uv, vec2(0.225, 0.077), 0.5);
		float e = g.x + (f3 - 0.5) * 0.004;
		float brick = smoothstep(0.004, 0.007 + w, e);
		float tone = hash(g.yz);
		vec3 b = col * (0.7 + 0.6 * tone) * mix(vec3(1.08, 0.95, 0.9), vec3(0.9, 0.95, 1.0), hash(g.yz + 7.0));
		b *= 0.85 + 0.3 * f2;
		vec3 mortar = vec3(dot(col, vec3(0.33))) * 1.2;
		col = mix(mortar, b, brick);
		h = brick * (0.004 + f2 * 0.0015) + f3 * 0.0006;
		rough = mix(0.95, 0.8, brick);
	} else if (look == 3) { // Painted cinder block.
		vec3 g = grid(uv, vec2(0.4, 0.2), 0.5);
		float block = smoothstep(0.003, 0.008 + w, g.x);
		float pits = smoothstep(0.62, 0.7, f3) * 0.6;
		col *= (0.9 + 0.15 * hash(g.yz)) * (1.0 - pits * 0.25) * mix(0.75, 1.0, block);
		h = block * 0.003 - pits * 0.0008 + f2 * 0.0006;
		rough = 0.75;
	} else if (look == 4) { // Striped wallpaper, curling at the seams.
		float stripe = step(0.5, fract(uv.x / 0.09));
		float motif = sin(uv.x * 70.0) * sin(y * 55.0 + sin(uv.x * 35.0) * 2.0);
		col *= mix(0.86, 1.08, stripe) * (0.95 + 0.06 * motif * (1.0 - stripe));
		float seam = fract(uv.x / 0.53);
		float s = min(seam, 1.0 - seam) * 0.53;
		float lift = smoothstep(0.004, 0.0, s);
		col *= 1.0 - 0.35 * lift;
		col *= 0.9 + 0.2 * f1;
		h = f3 * 0.0003 + lift * 0.0015;
		rough = 0.8;
	} else if (look == 5) { // Studio wall: padded fabric panels.
		vec3 g = grid(uv, vec2(0.6, 1.2), 0.0);
		float pad = smoothstep(0.0, 0.05, g.x);
		float weave = (sin(uv.x * 900.0) * sin(y * 900.0)) * 0.5 + 0.5;
		col *= (0.85 + 0.3 * hash(g.yz) * 0.4) * mix(0.5, 1.0, pad) * (0.92 + 0.08 * weave);
		h = pad * 0.02 + weave * 0.0002 * pad + f2 * 0.0008;
		rough = 0.97;
	} else if (look == 6) { // Wood panelling with grooves.
		float x = uv.x / 0.3;
		float s = min(fract(x), 1.0 - fract(x)) * 0.3;
		float groove = smoothstep(0.004 + w, 0.002, s);
		float board = floor(x);
		float grain = fine(vec2(uv.x * 4.0 + hash(vec2(board)) * 3.0, y * 0.25), 1.0);
		float rings = sin(grain * 40.0) * 0.5 + 0.5;
		col *= (0.8 + 0.35 * hash(vec2(board, 3.0))) * (0.8 + 0.25 * rings) * (1.0 - 0.6 * groove);
		h = -groove * 0.003 + rings * 0.0002;
		rough = 0.6 + 0.2 * f1;
	} else if (look == 7) { // Acoustic ceiling tiles in a metal grid.
		vec3 g = grid(uv, vec2(0.6, 0.6), 0.0);
		float tile = smoothstep(0.008, 0.012 + w, g.x);
		float fissure = smoothstep(0.6, 0.66, f3) + smoothstep(0.7, 0.74, fine(uv, 23.0));
		float sag = hash(g.yz);
		col *= mix(vec3(0.7), vec3(0.92 + 0.12 * sag), tile) * (1.0 - fissure * 0.25 * tile);
		float stain = smoothstep(0.55, 0.75, blot(uv, 0.3) + sag * 0.15);
		col *= mix(vec3(1.0), vec3(0.75, 0.62, 0.4), stain * tile);
		h = tile * 0.006 - fissure * 0.0008 * tile;
		rough = mix(0.4, 0.95, tile);
	} else if (look == 8 || look == 13) { // Concrete; the studio floor is concrete painted dark, worn through.
		h = (f1 * 0.5 + f2 * 0.3 + f3 * 0.2) * 0.0015;
		col *= 0.8 + 0.35 * f1;
		float pores = smoothstep(0.7, 0.76, fine(uv, 19.0));
		col *= 1.0 - pores * 0.3;
		h -= pores * 0.0006;
		float k = crack(uv, 0.3, 0.8);
		col *= 1.0 - 0.6 * k;
		h -= k * 0.002;
		if (look == 13) {
			float worn = smoothstep(0.5, 0.7, blot(uv, 0.35) + (f2 - 0.5) * 0.4);
			col = mix(col, col * 1.6 + vec3(0.02), worn);
			rough = mix(0.45, 0.85, worn);
		} else {
			rough = 0.9;
		}
	} else if (look == 9) { // Lino tiles, scuffed.
		vec3 g = grid(uv, vec2(0.3, 0.3), 0.0);
		float tile = smoothstep(0.0008, 0.002 + w, g.x);
		float check = mod(g.y + g.z, 2.0);
		col *= mix(0.78, 1.12, check) * (0.95 + 0.1 * hash(g.yz)) * (0.9 + 0.2 * f1) * mix(0.5, 1.0, tile);
		float scuff = smoothstep(0.55, 0.75, fine(vec2(uv.x * 0.3, uv.y * 3.0), 2.0) * blot(uv, 0.6) * 2.0);
		col *= 1.0 - scuff * 0.3;
		h = tile * 0.0008 + f3 * 0.0002;
		rough = 0.35 + 0.35 * f2 + scuff * 0.2;
	} else if (look == 10) { // Floorboards, staggered.
		vec2 b = vec2(uv.y, uv.x); // Boards run along one axis.
		vec3 g = grid(b, vec2(1.3, 0.14), 0.37);
		float gap = smoothstep(0.0015, 0.003 + w, g.x);
		float grain = fine(vec2(b.x * 0.15 + hash(g.yz) * 5.0, b.y * 3.0), 1.0);
		float rings = sin(grain * 50.0) * 0.5 + 0.5;
		col *= (0.7 + 0.5 * hash(g.yz)) * (0.8 + 0.25 * rings) * mix(0.25, 1.0, gap);
		h = gap * 0.002 + rings * 0.0003 + f2 * 0.0003;
		rough = 0.55 + 0.3 * f1;
	} else if (look == 11) { // Carpet: pile, matted and stained.
		float pile = fine(uv, 41.0);
		float matted = blot(uv, 0.5);
		col *= (0.75 + 0.5 * pile) * (0.85 + 0.3 * f1) * mix(0.75, 1.05, matted);
		float stain = smoothstep(0.7, 0.74, blot(uv + 3.7, 0.7));
		col *= 1.0 - 0.4 * stain;
		h = pile * 0.0012 * matted;
		rough = 1.0;
	} else if (look == 12) { // Playroom foam mats, faded colours, jigsaw edges.
		vec2 j = uv + vec2(sin(uv.y * 26.0), sin(uv.x * 26.0)) * 0.012;
		vec3 g = grid(j, vec2(0.6, 0.6), 0.0);
		float mat = smoothstep(0.002, 0.005 + w, g.x);
		float pick = hash(g.yz);
		vec3 tint = pick < 0.25 ? vec3(1.3, 0.7, 0.6) : pick < 0.5 ? vec3(0.7, 0.9, 1.3) : pick < 0.75 ? vec3(1.25, 1.15, 0.6) : vec3(0.75, 1.2, 0.8);
		col *= mix(vec3(1.0), tint, 0.6) * (0.85 + 0.2 * f2) * mix(0.4, 1.0, mat);
		h = mat * 0.006 + fine(uv, 30.0) * 0.0003;
		rough = 0.8;
	}
	return vec4(col, h);
}

void fragment() {
	vec3 n = world_normal;
	vec3 t;
	vec3 b;
	vec2 uv;
	bool wall = abs(n.y) < 0.7;
	if (wall) {
		t = normalize(cross(vec3(0.0, 1.0, 0.0), n));
		b = vec3(0.0, 1.0, 0.0);
	} else if (n.y > 0.0) {
		t = vec3(1.0, 0.0, 0.0);
		b = vec3(0.0, 0.0, -1.0);
	} else {
		t = vec3(1.0, 0.0, 0.0);
		b = vec3(0.0, 0.0, 1.0);
	}
	uv = vec2(dot(world_pos, t), dot(world_pos, b));
	float w = length(fwidth(world_pos)); // Metres per pixel: soften what is too fine to see.
	float rough;
	float r2;
	vec4 s = surf(uv, world_pos.y, w, rough);
	float e = max(w, 0.0015);
	float hu = surf(uv + vec2(e, 0.0), world_pos.y, w, r2).a;
	float hv = surf(uv + vec2(0.0, e), world_pos.y + (wall ? e : 0.0), w, r2).a;
	vec3 col = s.rgb;

	// Years of grime, and damp creeping up from the floor.
	float g = blot(uv, 0.11);
	col *= mix(0.6, 1.08, g);
	if (wall) {
		float rise = 0.45 + (blot(uv, 0.4) - 0.5) * 0.5;
		float damp = smoothstep(rise, 0.0, world_pos.y);
		col *= mix(vec3(1.0), vec3(0.55, 0.52, 0.42), damp);
		rough = mix(rough, 0.45, damp * 0.6);
		float drip = smoothstep(0.8, 0.95, fine(vec2(uv.x * 3.0, world_pos.y * 0.15), 1.0)) * smoothstep(0.6, 0.75, blot(uv, 0.25));
		col *= 1.0 - drip * 0.35;
	} else if (n.y > 0.0) {
		float dirt = smoothstep(0.55, 0.8, blot(uv + 11.0, 0.3));
		col *= 1.0 - dirt * 0.35;
	}

	// Relief, from the height across a step either way.
	float fade = smoothstep(0.03, 0.004, w);
	vec2 slope = vec2(hu - s.a, hv - s.a) / e * fade;
	vec3 wn = normalize(n - t * slope.x - b * slope.y);
	NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	ALBEDO = col;
	ROUGHNESS = rough;
	SPECULAR = 0.4;
}
