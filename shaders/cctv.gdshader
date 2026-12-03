shader_type canvas_item;
// Worn black-and-white security camera, laid over the whole feed.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
// Keep in step with NightView.LENS_BULGE, so clicks land on what is seen.
uniform float bulge = 0.16;
uniform float gain = 1.5;
uniform float color_left = 0.28;
uniform float blood = 0.0; // Only raised while the Understudy is in view.
uniform float noise = 0.075;

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

void fragment() {
	// Fish-eye lens, scaled so the corners of the picture stay in the corners.
	vec2 c = SCREEN_UV - 0.5;
	vec2 uv = 0.5 + c * (1.0 + bulge * dot(c, c)) / (1.0 + bulge * 0.5);

	// Tape wobble: a hair of sideways jitter, stronger inside a slow rolling band.
	float tick = floor(TIME * 24.0);
	float line = floor(uv.y * 360.0);
	float band = smoothstep(0.06, 0.0, abs(fract(uv.y - TIME * 0.07) - 0.5));
	uv.x += (hash(vec2(line, tick)) - 0.5) * (0.0008 + 0.005 * band);

	// Smeared, slightly split colour from a cheap sensor.
	vec3 col;
	col.r = texture(screen, uv + vec2(0.0013, 0.0)).r;
	vec3 sharp = texture(screen, uv).rgb;
	col.g = sharp.g;
	col.b = texture(screen, uv - vec2(0.0013, 0.0)).b;
	float grey = dot(col, vec3(0.3, 0.59, 0.11));
	col = mix(vec3(grey) * vec3(0.88, 1.06, 0.92), col, color_left);
	// Blood still reads as red. It is dark, so go by hue and lift it.
	float red = smoothstep(1.5, 2.2, sharp.r / (max(sharp.g, sharp.b) + 0.01)) * smoothstep(0.03, 0.08, sharp.r);
	col = mix(col, vec3(min(sharp.r * 2.2, 0.45), sharp.gb * 0.7), red * blood);
	// Lift the shadows without burning out the lit parts.
	col = col * gain / (1.0 + col * (gain - 0.85));

	col += (hash(floor(uv * vec2(640.0, 360.0)) + tick * 0.37) - 0.5) * noise;
	col += band * 0.018;
	col *= 0.86 + 0.14 * sin(uv.y * 360.0 * 6.28318);
	col *= 1.0 - smoothstep(0.35, 0.78, length(c * vec2(1.0, 0.9))) * 0.85;
	COLOR = vec4(max(col, 0.0), 1.0);
}
