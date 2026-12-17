package shaders;

import flixel.system.FlxAssets.FlxShader;

/**
 * Lightweight version.
 *
 * Original: 16 directions x 3 rings = 48 taps + center (49 texture reads per pixel).
 * Now:       8 directions x 2 rings = 16 taps + center (17 texture reads per pixel), about 65% fewer.
 *
 * Brightness is kept the same as the original (the original divided 49 samples by 33,
 * which gives a slight glow). Set GLOW to 1.0 for a plain, non-brightening blur.
 * Change BLUR_SIZE for a wider / narrower blur.
 */
class GaussianBlur extends FlxShader
{
    @:glFragmentSource('
        #pragma header

        uniform float iTime; // unused, kept so scripts that set it do not break

        const float BLUR_SIZE = 8.0;
        const float GLOW = 1.4848485;

        // 8 taps on a circle of radius r (no trig, no loops)
        vec4 ring(vec2 uv, vec2 r)
        {
            vec2 d = r * 0.70710678;
            vec4 sum = flixel_texture2D(bitmap, uv + vec2( r.x, 0.0));
            sum += flixel_texture2D(bitmap, uv + vec2(-r.x, 0.0));
            sum += flixel_texture2D(bitmap, uv + vec2(0.0,  r.y));
            sum += flixel_texture2D(bitmap, uv + vec2(0.0, -r.y));
            sum += flixel_texture2D(bitmap, uv + vec2( d.x,  d.y));
            sum += flixel_texture2D(bitmap, uv + vec2(-d.x,  d.y));
            sum += flixel_texture2D(bitmap, uv + vec2( d.x, -d.y));
            sum += flixel_texture2D(bitmap, uv + vec2(-d.x, -d.y));
            return sum;
        }

        void main()
        {
            vec2 uv = openfl_TextureCoordv;
            vec2 radius = BLUR_SIZE / openfl_TextureSize;

            vec4 color = flixel_texture2D(bitmap, uv);
            color += ring(uv, radius * 0.5);
            color += ring(uv, radius);

            gl_FragColor = color * (GLOW / 17.0);
        }
    ')
    public function new()
    {
        super();
    }
}
