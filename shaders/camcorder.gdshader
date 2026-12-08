shader_type canvas_item;
// A many-times-copied VHS tape, laid over everything seen in first person:
// detail melts into soft blobs with halos, colour bleeds, blacks turn navy.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform vec2 sway = vec2(0.0); // Hand shake in UV, set by CamcorderLayer.
uniform float zoom = 1.07; // Set by CamcorderLayer; fits the picture inside the border.
uniform float fuzz = 0.31; // How far detail melts: 0 is sharp, 2 is a ruined tape.
uniform float grain = 1.0;
uniform vec2 border = vec2(0.0375, 0.04); // Black edge, as a share of the screen.
uniform float glitch = 0.0; // 1 during a jumpscare.
uniform vec4 clear = vec4(0.0); // A part shown untouched (x, y, width, height in picture UV).

const vec3 LUMA = vec3(0.3, 0.59, 0.11);

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

// Mean colour and evenness of one quarter of the area around a point.
vec4 quarter(sampler2D tex, vec2 uv, vec2 dir) {
	vec3 sum = vec3(0.0);
	float squares = 0.0;
	for (int y = 0; y < 4; y++) {
		for (int x = 0; x < 4; x++) {
			vec3 c = texture(tex, uv + vec2(float(x), float(y)) * dir).rgb;
			float l = dot(c, LUMA);
			sum += c;
			squares += l * l;
		}
	}
	sum /= 16.0;
	float mean = dot(sum, LUMA);
	return vec4(sum, max(squares / 16.0 - mean * mean, 0.0));
}

void fragment() {
	vec2 uv = 0.5 + (SCREEN_UV - 0.5) * zoom + sway;
	if (all(greaterThanEqual(uv, clear.xy)) && all(lessThan(uv, clear.xy + clear.zw))) {
		COLOR = vec4(texture(screen, uv).rgb, 1.0);
	} else {
		float tick = floor(TIME * 30.0);
		float line = floor(SCREEN_UV.y * 480.0);

		// A slow wave down the tape, and now and then a tracking tear.
		float slot = floor(TIME * 0.35);
		float tear_at = fract(TIME * 0.35) * 1.3 - 0.15;
		float tear = step(0.72, hash(vec2(slot, 7.0))) * smoothstep(0.03, 0.0, abs(SCREEN_UV.y - tear_at));
		float rip = step(0.93, hash(vec2(floor(SCREEN_UV.y * 22.0), tick))) * glitch;
		float jitter = hash(vec2(line, tick)) - 0.5;
		uv.x += sin(SCREEN_UV.y * 9.0 + TIME * 1.7) * 0.0006;
		uv.x += jitter * (0.0008 + 0.012 * tear + 0.09 * rip);

		// Melt: each point takes the colour of its most even neighbouring quarter,
		// which keeps outlines but turns texture into blobs.
		vec2 px = vec2(0.00135, 0.0021) * fuzz;
		vec3 melted = vec3(0.0);
		float total = 0.0;
		for (int i = 0; i < 4; i++) {
			vec2 dir = vec2(i % 2 == 0 ? -px.x : px.x, i < 2 ? -px.y : px.y);
			vec4 q = quarter(screen, uv, dir);
			float w = 1.0 / (0.00002 + q.a * q.a * 60.0 + q.a * 0.02);
			melted += q.rgb * w;
			total += w;
		}
		melted /= total;

		// Then a soft lens over the top, so the blobs have no hard sides.
		vec3 soft = vec3(0.0);
		total = 0.0;
		for (int i = 0; i < 32; i++) { // A sunflower of samples, denser in the middle.
			float r = sqrt((float(i) + 0.5) / 32.0);
			float a = float(i) * 2.39996;
			float w = exp(-r * r * 2.2);
			soft += texture(screen, uv + vec2(cos(a) * 0.5625, sin(a)) * r * 0.0105 * fuzz).rgb * w;
			total += w;
		}
		melted = mix(melted, soft / total, 0.8);

		// The recorder's sharpening leaves halos beside every edge.
		vec3 wide = vec3(0.0);
		vec3 glow = vec3(0.0);
		for (int i = 0; i < 12; i++) {
			float a = float(i) * 0.5236;
			vec3 c = texture(screen, uv + vec2(cos(a) * 0.5625, sin(a)) * (i % 2 == 0 ? 0.026 : 0.016)).rgb;
			wide += c / 12.0;
			glow += max(texture(screen, uv + vec2(cos(a) * 0.5625, sin(a)) * 0.02).rgb - 0.55, 0.0) / 12.0;
		}
		float luma = dot(melted, LUMA);
		luma += clamp(luma - dot(wide, LUMA), -0.1, 0.12) * 0.8;

		// Colour is recorded far more coarsely than brightness, and late.
		vec3 smear = vec3(0.0);
		for (int i = 0; i < 10; i++) {
			smear += texture(screen, uv - vec2(float(i) * 0.0017 - 0.0046, (float(i % 3) - 1.0) * 0.0031) * fuzz).rgb;
		}
		smear /= 10.0;
		vec3 chroma = mix(melted - dot(melted, LUMA), smear - dot(smear, LUMA), 0.6);
		vec3 col = vec3(max(luma, 0.0)) + chroma * 1.5;
		col += glow * vec3(0.5, 0.55, 0.6);

		// Grade: gold in the light, teal in the gloom, navy instead of black.
		float lit = smoothstep(0.02, 0.3, luma);
		float white = smoothstep(0.55, 0.95, luma);
		vec3 tint = mix(vec3(0.82, 1.06, 1.14), vec3(1.12, 1.0, 0.72), lit);
		col *= mix(tint, vec3(0.98, 1.0, 1.0), white) * 1.12;
		col = max(col, 0.0);
		col = col * (1.0 - vec3(0.028, 0.044, 0.064)) + vec3(0.028, 0.044, 0.064);

		float speck = hash(floor(SCREEN_UV * vec2(480.0, 360.0)) + tick * 0.371) - 0.5;
		col += speck * (grain * (0.012 + 0.035 * sqrt(max(luma, 0.0))) + 0.35 * tear + 0.3 * rip);
		col *= 0.975 + 0.025 * sin(SCREEN_UV.y * 480.0 * 6.28318);
		col *= 1.0 - smoothstep(0.45, 0.85, length(SCREEN_UV - 0.5)) * 0.5;

		// The frame ends in soft black, with slightly rounded corners.
		vec2 size = vec2(1.7778, 1.0);
		vec2 inside = (0.5 - border) * size - 0.012;
		vec2 past = abs(SCREEN_UV - 0.5) * size - inside;
		float edge = length(max(past, 0.0)) - 0.012;
		col *= smoothstep(0.003, -0.003, edge);
		COLOR = vec4(max(col, 0.0), 1.0);
	}
}
