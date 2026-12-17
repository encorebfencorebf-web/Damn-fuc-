package shaders;

import flixel.system.FlxAssets.FlxShader;

/**
 * The original file was not valid GLSL (`vec3 blendLighten(base:Vec3, blend:Vec3) : Vec3`,
 * and a vec4 passed to a vec3 function), so the shader could never compile.
 * This is a working version of what it was clearly meant to do:
 * a standard "overlay" blend with the color in `uBlendColor` (rgb), faded in by its alpha.
 * It pairs with BlendModeEffect, which sets `uBlendColor`.
 */
class OverlayShader extends FlxShader
{
	@:glFragmentSource('
		#pragma header
		uniform vec4 uBlendColor;

		void main()
		{
			vec4 base = texture2D(bitmap, openfl_TextureCoordv);

			// overlay: multiply on dark base, screen on bright base
			vec3 overlay = mix(
				1.0 - 2.0 * (1.0 - base.rgb) * (1.0 - uBlendColor.rgb),
				2.0 * base.rgb * uBlendColor.rgb,
				step(base.rgb, vec3(0.5))
			);

			gl_FragColor = vec4(mix(base.rgb, overlay, uBlendColor.a), base.a);
		}')
	public function new()
	{
		super();
	}
}
