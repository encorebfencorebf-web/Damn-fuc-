package shaders;

import flixel.system.FlxAssets.FlxShader;

class BlendEffect {
    public var shader(default, null):BlendEffectShader = new BlendEffectShader();

    public var blendMode(default, set):Int;

    function set_blendMode(val:Int):Int
    {
        blendMode = val;
        shader.blendMode.value = [val];
        return val;
    }

    public function new()
    {
        blendMode = 0;
    }
}

/**
 * Same blend functions and the same result as before. What changed:
 * - the texture is read ONCE (the original read the same pixel 3 times: upper, lower and alpha)
 * - uv is openfl_TextureCoordv directly (the original multiplied by the texture size and divided it back)
 * - no global variables initialised from varyings / uniforms (strict mobile GLSL drivers reject that)
 */
class BlendEffectShader extends FlxShader {
    @:glFragmentSource('
    #pragma header

    uniform int blendMode;

    // Darken
    vec3 darken (vec3 target, vec3 blend) {
        return min (target, blend);
    }

    // Multiply
    vec3 multiply (vec3 target, vec3 blend) {
        return target*blend;
    }

    // Color Burn
    vec3 colorBurn (vec3 target, vec3 blend) {
        return 1.0 - (1.0 - target)/ blend;
    }

    // Linear Burn
    vec3 linearBurn (vec3 target, vec3 blend) {
        return target + blend - 1.0;
    }

    // Lighten
    vec3 lighten (vec3 target, vec3 blend) {
        return max (target, blend);
    }

    // Screen
    vec3 screen (vec3 target, vec3 blend) {
        return 1.0 - (1.0 - target) * (1.0 - blend);
    }

    // Color Dodge
    vec3 colorDodge (vec3 target, vec3 blend) {
        return blend / (1.0 - target);
    }

    // Linear Dodge
    vec3 linearDodge (vec3 target, vec3 blend) {
        return target + blend;
    }

    // Overlay
    vec3 overlay (vec3 target, vec3 blend) {
        vec3 temp;
        temp.x = (target.x > 0.5) ? (1.0-(1.0-2.0*(target.x-0.5))*(1.0-blend.x)) : (2.0*target.x)*blend.x;
        temp.y = (target.y > 0.5) ? (1.0-(1.0-2.0*(target.y-0.5))*(1.0-blend.y)) : (2.0*target.y)*blend.y;
        temp.z = (target.z > 0.5) ? (1.0-(1.0-2.0*(target.z-0.5))*(1.0-blend.z)) : (2.0*target.z)*blend.z;
        return temp;
    }

    // Soft Light
    vec3 softLight (vec3 target, vec3 blend) {
        vec3 temp;
        temp.x = (blend.x > 0.5) ? (1.0-(1.0-target.x)*(1.0-(blend.x-0.5))) : (target.x * (blend.x + 0.5));
        temp.y = (blend.y > 0.5) ? (1.0-(1.0-target.y)*(1.0-(blend.y-0.5))) : (target.y * (blend.y + 0.5));
        temp.z = (blend.z > 0.5) ? (1.0-(1.0-target.z)*(1.0-(blend.z-0.5))) : (target.z * (blend.z + 0.5));
        return temp;
    }

    // Hard Light
    vec3 hardLight (vec3 target, vec3 blend) {
        vec3 temp;
        temp.x = (blend.x > 0.5) ? (1.0-(1.0-target.x)*(1.0-2.0*(blend.x-0.5))) : (target.x * (2.0*blend.x));
        temp.y = (blend.y > 0.5) ? (1.0-(1.0-target.y)*(1.0-2.0*(blend.y-0.5))) : (target.y * (2.0*blend.y));
        temp.z = (blend.z > 0.5) ? (1.0-(1.0-target.z)*(1.0-2.0*(blend.z-0.5))) : (target.z * (2.0*blend.z));
        return temp;
    }

    // Vivid Light
    vec3 vividLight (vec3 target, vec3 blend) {
        vec3 temp;
        temp.x = (blend.x > 0.5) ? (1.0-(1.0-target.x)/(2.0*(blend.x-0.5))) : (target.x / (1.0-2.0*blend.x));
        temp.y = (blend.y > 0.5) ? (1.0-(1.0-target.y)/(2.0*(blend.y-0.5))) : (target.y / (1.0-2.0*blend.y));
        temp.z = (blend.z > 0.5) ? (1.0-(1.0-target.z)/(2.0*(blend.z-0.5))) : (target.z / (1.0-2.0*blend.z));
        return temp;
    }

    // Linear Light
    vec3 linearLight (vec3 target, vec3 blend) {
        vec3 temp;
        temp.x = (blend.x > 0.5) ? (target.x)+(2.0*(blend.x-0.5)) : (target.x +(2.0*blend.x-1.0));
        temp.y = (blend.y > 0.5) ? (target.y)+(2.0*(blend.y-0.5)) : (target.y +(2.0*blend.y-1.0));
        temp.z = (blend.z > 0.5) ? (target.z)+(2.0*(blend.z-0.5)) : (target.z +(2.0*blend.z-1.0));
        return temp;
    }

    // Pin Light
    vec3 pinLight (vec3 target, vec3 blend) {
        vec3 temp;
        temp.x = (blend.x > 0.5) ? (max (target.x, 2.0*(blend.x-0.5))) : (min(target.x, 2.0*blend.x));
        temp.y = (blend.y > 0.5) ? (max (target.y, 2.0*(blend.y-0.5))) : (min(target.y, 2.0*blend.y));
        temp.z = (blend.z > 0.5) ? (max (target.z, 2.0*(blend.z-0.5))) : (min(target.z, 2.0*blend.z));
        return temp;
    }

    // Difference
    vec3 difference (vec3 target, vec3 blend) {
        return abs (target - blend);
    }

    // Exclusion
    vec3 exclusion (vec3 target, vec3 blend) {
        return 0.5 - 2.0*(target-0.5)*(blend-0.5);
    }

    // Subtract (thanks to Brandondorf9999)
    vec3 subtract (vec3 target, vec3 blend) {
        return target - blend;
    }

    // Divide (thanks to Brandondorf9999)
    vec3 divide (vec3 target, vec3 blend) {
        return target/blend;
    }

    vec3 reflectt(vec3 target, vec3 blend) {
        return (target * target) / (1.0 - blend);
    }

    void main() {
        // one read; upper and lower layer were the same pixel in the original too
        vec4 tex = flixel_texture2D(bitmap, openfl_TextureCoordv);
        vec3 c = tex.rgb;

        vec3 finalImage = vec3(0.0);

        if (blendMode==0) finalImage = darken(c, c);
        else if (blendMode==1) finalImage = multiply(c, c);
        else if (blendMode==2) finalImage = colorBurn(c, c);
        else if (blendMode==3) finalImage = linearBurn(c, c);
        else if (blendMode==4) finalImage = lighten(c, c);
        else if (blendMode==5) finalImage = screen(c, c);
        else if (blendMode==6) finalImage = colorDodge(c, c);
        else if (blendMode==7) finalImage = linearDodge(c, c);
        else if (blendMode==8) finalImage = overlay(c, c);
        else if (blendMode==9) finalImage = softLight(c, c);
        else if (blendMode==10) finalImage = hardLight(c, c);
        else if (blendMode==11) finalImage = vividLight(c, c);
        else if (blendMode==12) finalImage = linearLight(c, c);
        else if (blendMode==13) finalImage = pinLight(c, c);
        else if (blendMode==14) finalImage = difference(c, c);
        else if (blendMode==15) finalImage = exclusion(c, c);
        else if (blendMode==16) finalImage = subtract(c, c);
        else if (blendMode==17) finalImage = divide(c, c);
        else if (blendMode==18) finalImage = reflectt(c, c);

        gl_FragColor = vec4(finalImage, tex.a);
    }')

    public function new()
    {
        super();
    }
}
