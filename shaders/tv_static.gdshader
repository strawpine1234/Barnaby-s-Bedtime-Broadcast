shader_type canvas_item;
// Chunky TV static: every block is a fresh random grey on every frame, with the odd torn strip and a few white flecks.
float hash(vec2 p, float t) {
	vec3 q = fract(vec3(p.xyx) * 0.1031 + t * 0.0713);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}
void fragment() {
	float fade = COLOR.a; // The node's modulate alpha, so the static can fade in and out.
	float t = floor(TIME * 60.0);
	float strip = floor(UV.y * 48.0);
	float torn = step(0.82, hash(vec2(strip, 7.0), t)); // Some strips slide sideways.
	vec2 slid = vec2(UV.x + torn * hash(vec2(strip, 3.0), t), UV.y);
	vec2 cell = floor(slid * vec2(183.0, 103.0));
	float n = hash(cell, t);
	n = pow(n, 0.8) * (0.55 + 0.65 * hash(cell + 91.0, t + 5.0));
	n += step(0.985, hash(cell + 17.0, t + 11.0)) * 0.6; // White flecks.
	COLOR = vec4(vec3(clamp(n, 0.0, 1.0)), fade);
}
