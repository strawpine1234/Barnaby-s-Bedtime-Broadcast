shader_type spatial;
render_mode unshaded, fog_disabled, cull_disabled, shadows_disabled;
// The pinpoint of white an animatronic's eye shows in the dark: a billboard dot that stays a few pixels wide
// however far off it is, and only shows when the eye faces the viewer.

uniform float radius = 0.0016;
uniform float least_pixels = 0.8; // So a far-off or camera-view dot does not vanish.

void vertex() {
	vec3 centre = (MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	vec3 ahead = normalize(mat3(MODELVIEW_MATRIX) * vec3(0.0, 0.0, 1.0));
	float away = max(-centre.z, 0.05);
	float pixel = 2.0 * away / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float r = dot(ahead, normalize(-centre)) > 0.1 ? max(radius, pixel * least_pixels) : 0.0;
	// Drawn a little towards the viewer so the eye it sits on does not cut it in half.
	float pull = min(r + 0.015, away * 0.5);
	vec3 corner = (centre + vec3(VERTEX.xy * 2.0 * r, 0.0)) * ((away - pull) / away);
	POSITION = PROJECTION_MATRIX * vec4(corner, 1.0);
}

void fragment() {
	if (length(UV - 0.5) > 0.5) {
		discard;
	}
	ALBEDO = vec3(2.5);
}
