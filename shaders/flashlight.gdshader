shader_type canvas_item;
// The power is out: nothing is visible outside the beam.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform vec2 aim = vec2(0.5); // Beam centre in screen UV.
uniform float power = 0.0; // 0 is off, 1 is full.
uniform float radius = 0.3; // In screen heights.

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

void fragment() {
	vec2 d = (SCREEN_UV - aim) * vec2(16.0 / 9.0, 1.0);
	float r = length(d) / radius;
	float core = smoothstep(1.0, 0.25, r);
	float ring = smoothstep(0.12, 0.0, abs(r - 0.82)) * 0.1; // Cheap reflector.
	float spill = smoothstep(2.1, 0.6, r) * 0.1;
	float beam = (core * 0.95 + ring + spill) * power;
	vec3 col = texture(screen, SCREEN_UV).rgb * beam * vec3(1.5, 1.4, 1.2);
	float grain = hash(floor(SCREEN_UV * vec2(960.0, 540.0)) + floor(TIME * 20.0) * 0.37);
	COLOR = vec4(max(col + (grain - 0.5) * 0.03 * (0.15 + beam), 0.0), 1.0);
}
