package shaders;

import flixel.system.FlxAssets.FlxShader;

class OutlineEffect {
    public var shader(default, null):OutlineShader = new OutlineShader();
    public var thickness(default, set):Float = 0.0;

    private function set_thickness(value:Float) {
        thickness = value;
        shader.thickness.value = [thickness];
        return thickness;
    }

    public function new()
    {
        shader.thickness.value = [4.5];
    }
}

/**
 * Same output as before, 3 texture reads. The work here was only cleanup:
 * - no global variables initialised from varyings (strict mobile GLSL drivers reject that)
 * - no fragCoord / iResolution round trip (uv was just openfl_TextureCoordv)
 */
class OutlineShader extends FlxShader {
    @:glFragmentSource('
    #pragma header

    // unused, kept so scripts that set them do not break
    uniform float iTime;
    uniform float uTime;
    uniform vec4 iMouse;

    uniform float thickness;

    void main()
    {
        vec2 uv = openfl_TextureCoordv;
        vec2 off = thickness / openfl_TextureSize;

        vec4 c1 = flixel_texture2D(bitmap, uv);
        vec4 c2 = flixel_texture2D(bitmap, uv + vec2(off.x, 0.0));
        vec4 c3 = flixel_texture2D(bitmap, uv + vec2(0.0, off.y));

        gl_FragColor = vec4(length((c1 - c2) + (c1 - c3)));
    }')

    public function new()
    {
        super();
    }
}
