shader_type canvas_item;
// The snow behind "SIGNAL LOST": a lost picture, with a bright bar rolling up it.

void fragment() {
	vec2 grain = floor(UV * vec2(426.0, 240.0));
	float frame = mod(floor(TIME * 30.0), 89.0);
	float n = fract(sin(dot(grain + frame * vec2(7.31, 3.17), vec2(12.9898, 78.233))) * 43758.5453);
	float roll = 1.0 + 0.5 * smoothstep(0.12, 0.0, abs(fract(UV.y - TIME * 0.45) - 0.5));
	COLOR = vec4(vec3(n * 0.5 * roll * (0.85 + 0.15 * sin(UV.y * 900.0))), 1.0);
}
