package shaders;

import flixel.system.FlxAssets.FlxShader;

class Desaturation {
    public var shader(default, null):DesaturationFilter = new DesaturationFilter();
    public var desaturationAmount(default, set):Float = 0;

    private function set_desaturationAmount(value:Float) {
        desaturationAmount = value;
        shader.desaturationAmount.value = [desaturationAmount];
        return desaturationAmount;
    }

    public function new() {
        shader.desaturationAmount.value = [0.0];
    }
}

/**
 * Changes from the original:
 * - metadata is `@:glFragmentSource` (the original had `@glFragmentSource`, without the colon)
 * - uniform defaults (`uniform float x = 0.0;`) are not valid in GLSL ES 1.00 (mobile),
 *   so the same defaults are now set from Haxe in the constructor
 * - the sine wave is skipped when `amplitude` is 0
 *
 * NOTE: the original defaults (amplitude -0.1, frequency 8) bend the image sideways even
 * when desaturationAmount is 0. They are kept so the look does not change. If that wave is
 * not wanted, set `amplitude.value = [0.0]` and it costs nothing.
 */
class DesaturationFilter extends FlxShader {
    @:glFragmentSource('
        #pragma header

        uniform float desaturationAmount;
        uniform float distortionTime;
        uniform float amplitude;
        uniform float frequency;

        void main()
        {
            vec2 uv = openfl_TextureCoordv;
            if (amplitude != 0.0)
                uv.x += sin(uv.y * frequency + distortionTime) * amplitude;

            vec4 tex = texture2D(bitmap, uv);
            float gray = dot(tex.rgb, vec3(0.2126, 0.7152, 0.0722));
            gl_FragColor = vec4(mix(vec3(gray), tex.rgb, desaturationAmount), tex.a);
        }
    ')
    public function new()
    {
        super();
        desaturationAmount.value = [0.0];
        distortionTime.value = [0.0];
        amplitude.value = [-0.1];
        frequency.value = [8.0];
    }
}
