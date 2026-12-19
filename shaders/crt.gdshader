shader_type canvas_item;
// The old television on the title screen: a badly tuned tube.

uniform float power = 1.0; // 0 is off; the picture opens from a bright line.
uniform float fuzz = 1.0; // How badly tuned it is; rises for a moment now and then.
// Keep in step with TitleView.BULGE, so clicks land on what is seen.
uniform float bulge = 0.14;
uniform vec3 snow_tint = vec3(0.8, 0.93, 1.08); // Colour of the static.
uniform vec3 snow_add = vec3(0.05, 0.07, 0.1); // Light the static adds on top.
uniform bool clean = false; // No snow, tearing, colour split or scan lines: for the concept art.

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 456.21));
	p += dot(p, p + 45.32);
	return fract(p.x * p.y);
}

void fragment() {
	vec2 c = UV - 0.5;
	vec2 uv = 0.5 + c * (1.0 + bulge * dot(c, c)) / (1.0 + bulge * 0.25);
	// Switching on: a line across the middle that opens up.
	float tall = max(smoothstep(0.35, 0.9, power), 0.004);
	float wide = max(smoothstep(0.0, 0.35, power), 0.001);
	vec2 open = 0.5 + (uv - 0.5) / vec2(wide, tall);
	float inside = step(abs(open.x - 0.5), 0.5) * step(abs(open.y - 0.5), 0.5);

	float tick = floor(TIME * 24.0);
	float line = floor(uv.y * 240.0);
	// A band of worse reception rolls slowly up the tube.
	float band = smoothstep(0.1, 0.0, abs(fract(uv.y + TIME * 0.09) - 0.5));
	vec2 p = open;
	p.x += (hash(vec2(line, tick)) - 0.5) * (0.005 + 0.03 * band) * fuzz;
	p.x += sin(uv.y * 9.0 + TIME * 1.3) * 0.002 * fuzz;

	// Colour that has come apart, with a ghost of the picture to the right.
	vec3 col;
	col.r = texture(TEXTURE, p + vec2(0.0035, 0.0)).r;
	col.g = texture(TEXTURE, p).g;
	col.b = texture(TEXTURE, p - vec2(0.0035, 0.0)).b;
	col += texture(TEXTURE, p - vec2(0.022, 0.0)).rgb * 0.13;
	col += texture(TEXTURE, p + vec2(0.0, 0.006)).rgb * 0.1;

	// Snow, coarse and streaky, thicker in the band.
	float snow = hash(vec2(floor(uv.x * 260.0), line) + tick * 7.13);
	float coarse = hash(vec2(floor(uv.x * 70.0), floor(uv.y * 120.0)) - tick * 3.7);
	float s = mix(snow, coarse, 0.35);
	col = mix(col, vec3(s * s * 0.9) * snow_tint, clamp((0.2 + 0.4 * band) * fuzz, 0.0, 0.92));
	col += snow_add * s * fuzz;

	col *= 0.82 + 0.18 * sin(uv.y * 240.0 * 6.2832);
	col *= 1.0 - 1.5 * dot(c, c);
	col += vec3(0.7, 0.85, 1.0) * (1.0 - smoothstep(0.35, 1.0, power)) * step(0.001, power);
	col *= inside * step(0.001, power);

	if (clean) {
		col = texture(TEXTURE, open).rgb * inside * step(0.001, power);
	}

	// Rounded corners of the tube, and a soft reflection on the glass.
	vec2 q = abs(c) - vec2(0.5) + vec2(0.07, 0.09);
	float corner = length(max(q, 0.0) / vec2(0.07, 0.09));
	float mask = 1.0 - smoothstep(0.93, 1.0, corner);
	col += vec3(0.02, 0.025, 0.03) * smoothstep(0.5, 0.0, length(c - vec2(-0.25, -0.3))) * (clean ? 0.0 : 1.0);
	COLOR = vec4(col * mask, 1.0);
}
