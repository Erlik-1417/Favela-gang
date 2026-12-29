"""Writes the two new facade shaders of A-SCENE1-LANE-04 from FavelaTriplanarLitBroken.shader, which is only read. Run: python make_shaders.py
FavelaTriplanarLitCoats.shader   the broken plaster, and under its paint an older coat of paint that shows where the new one came off, or paint that ends in an uneven roller edge at arm's reach
FavelaTriplanarLitTiles.shader   20 cm wall tiles with a thin diamond line; some replaced, some fallen off, dirt in the joints and at the foot. Every tile is drawn from its own random number, so nothing repeats"""
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../unity/FavelaURPTest/Assets/Favela/Shaders/"); T = open(S + "FavelaTriplanarLitBroken.shader", encoding="utf8", newline="").read(); assert "\r\n" not in T or T.count("\r\n") == T.count("\n"); CR = "\r\n" in T; T = T.replace("\r\n", "\n")


def one(t, a, b):
    assert t.count(a) == 1, (t.count(a), a[:80]); return t.replace(a, b)


def write(name, t):
    open(S + name + ".shader", "w", encoding="utf8", newline="").write(t.replace("\n", "\r\n") if CR else t); print(name, len(t.splitlines()), "lines")


HEAD = T[:T.index('Shader "Favela/TriplanarLitBroken"')]
# ================================================================================================ coats of paint
c = """// Favela/TriplanarLitCoats - A-SCENE1-LANE-04. Written by verification/A-SCENE1-LANE-04/scripts/make_shaders.py from FavelaTriplanarLitBroken.shader; same passes, projection, broken plaster and weathering (see there). What is new:
//   - _CoatStrength 1: an older coat of paint (_CoatColor) shows where the new one came off. Its field is the peel field of the broken plaster at another place and scale (_CoatScale, _CoatThreshold), with the fine noise and the grain of the shared break maps on the edge.
//   - _ReachStrength 1: the paint ends at _ReachY, as high as an arm with a roller reaches; bare cement (_ReachColor) above. Every roller stroke (_ReachStroke metres wide) stops at its own height and gets thin before it ends.
//   - everything is taken at world coordinates, so nothing repeats on a wall. Fallen plaster lies over both.
""" + T[T.index('Shader "Favela/TriplanarLitBroken"'):]
c = one(c, 'Shader "Favela/TriplanarLitBroken"', 'Shader "Favela/TriplanarLitCoats"')
c = one(c, """        _StreakStrength ("Rain Runoff Streaks", Range(0, 1)) = 0
""", """        _StreakStrength ("Rain Runoff Streaks", Range(0, 1)) = 0
        [Header(Coats of paint)]
        _CoatStrength ("Older coat shows (0 = off)", Range(0, 1)) = 0
        _CoatColor ("Older coat / photo average", Color) = (1, 0.8, 0.8, 1)
        _CoatScale ("Older coat frequency (1/m)", Range(0.1, 3)) = 1.6
        _CoatThreshold ("Older coat threshold (higher = sparser)", Range(0.5, 0.9)) = 0.69
        _ReachStrength ("Paint ends at arm's reach (0 = off)", Range(0, 1)) = 0
        _ReachY ("Mean height of the roller edge (world Y)", Float) = 7.3
        _ReachStroke ("Width of a roller stroke (m)", Range(0.05, 0.5)) = 0.19
        _ReachColor ("Bare cement / photo average", Color) = (0.9, 0.93, 0.94, 1)
""")
c = one(c, """            half _StreakStrength;
""", """            half _StreakStrength;
            half _CoatStrength;
            half4 _CoatColor;
            float _CoatScale;
            float _CoatThreshold;
            half _ReachStrength;
            float _ReachY;
            float _ReachStroke;
            half4 _ReachColor;
""")
c = one(c, "        float FavelaPeelField(float3 posWS)\n        {\n            float3 x = posWS * _PeelScale;", """        float FavelaPeelFieldAt(float3 posWS, float scale)
        {
            float3 x = posWS * scale;""")
c = one(c, """            return FavelaFbm3(x) + (zone - 0.5) * 0.18;
        }
""", """            return FavelaFbm3(x) + (zone - 0.5) * 0.18;
        }
        float FavelaPeelField(float3 posWS) { return FavelaPeelFieldAt(posWS, _PeelScale); }
""")
c = one(c, "            // macro tone / roughness variation (two octaves of 3D value noise, world space)\n", """            // coats of paint, before all weathering
            if (_CoatStrength + _ReachStrength > 0.0h)
            {
                float2 wc = float2(p.hAlong, posWS.y); float pxC = pixelWS * 0.7, lodC = max(0.0, log2(pxC * _BreakMaps.x * _BreakMaps.w) - 1.0), nearC = saturate(1.6 - pxC / 0.006);
                float grainC = (SAMPLE_TEXTURE2D_LOD(_BreakCells, sampler_LinearRepeat, wc * _BreakMaps.y, 0).b - 0.5) * nearC;
                half3 plain = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, (p.w.x > 0.5h ? p.uvSide : p.uvTop) + float2(0.6, 0.35), p.w.x > 0.5h ? p.dxSide : p.dxTop, p.w.x > 0.5h ? p.dySide : p.dyTop).rgb;
                if (_CoatStrength > 0.0h)
                {
                    float f = FavelaPeelFieldAt(posWS + 57.3, _CoatScale) + FavelaBreakNoise(wc * _BreakMaps.x, lodC) * 0.055 + FavelaBreakNoise(wc * _BreakMaps.x * 3.7 + 0.31, lodC + 1.9) * 0.022 + grainC * 0.016 - _CoatThreshold;
                    float aa = max(0.0030, pxC * _CoatScale * 0.9); half off = (half)smoothstep(-aa, aa, f) * _CoatStrength;
                    half rim = (half)(exp(-pow((f + 0.004) / (0.0045 + aa), 2.0)) * nearC);         // the torn edge of the new paint catches a little light
                    half thin = (half)smoothstep(-0.085, 0.0, f) * 0.16h;                               // close to the bare places the new paint is worn thin
                    half3 older = plain * _CoatColor.rgb * (0.90h + 0.20h * (half)FavelaValueNoise3(posWS * 5.3 + 2.2));
                    albedo = lerp(lerp(albedo, older, thin * _CoatStrength), older, off) * (1.0h + 0.10h * rim * (1.0h - off) - 0.16h * rim * off);
                }
                if (_ReachStrength > 0.0h)
                {
                    float st = wc.x / _ReachStroke + 0.35 * FavelaValueNoise3(float3(wc.x * 1.3, wc.y * 0.7, 5.5)), id = floor(st), fr = st - id, h0 = FavelaHash13(float3(id, 3.0, 7.0)), h1 = FavelaHash13(float3(id + 1.0, 3.0, 7.0));
                    float edge = _ReachY + (FavelaFbm3(float3(wc.x * 2.6, 1.7, 3.3)) - 0.5) * 0.62 + (lerp(h0, h1, smoothstep(0.82, 1.0, fr)) - 0.5) * 0.20 - pow(abs(fr * 2.0 - 0.9), 3.0) * 0.035;
                    float bristle = FavelaBreakNoise(float2(wc.x * 2.2, wc.y * 0.16) * _BreakMaps.x, lodC + 1.1) * 0.22 + FavelaBreakNoise(wc * _BreakMaps.x * 2.1, lodC + 1.1) * 0.10 + grainC * 0.05;
                    float d = edge - wc.y, aa = max(0.004, pxC); half paint = (half)smoothstep(-aa, aa, d + bristle);
                    half dry = (half)(smoothstep(0.30, 0.02, d) * smoothstep(-0.02, 0.05, grainC * 0.35 + FavelaBreakNoise(wc * _BreakMaps.x * 4.3, lodC + 2.1) * 0.30)) * 0.55h;      // the roller runs dry
                    half3 bare = plain * _ReachColor.rgb * (0.84h + 0.32h * (half)FavelaValueNoise3(posWS * 2.9 + 7.7));
                    paint = lerp(1.0h, paint * (1.0h - dry), _ReachStrength); albedo = lerp(bare, albedo, paint); smooth = lerp(min(smooth, 0.06h), smooth, paint);
                }
            }

            // macro tone / roughness variation (two octaves of 3D value noise, world space)
""")
write("FavelaTriplanarLitCoats", c)
# ================================================================================================ wall tiles
a, b = T.index("        HLSLINCLUDE"), T.index("        TEXTURE2D(_BaseMap);"); noise = T[T.index("        // ------------------------------------------------------------------ procedural noise"):T.index("        // Peeling-plaster field:")]; ground = T[T.index("        // Real ground Y under world XZ"):T.index("        // ------------------------------------------------------------------ projection")]; passes = T[T.index("        ENDHLSL\n"):]
t = """// Favela/TriplanarLitTiles - A-SCENE1-LANE-04. Written by verification/A-SCENE1-LANE-04/scripts/make_shaders.py; the passes, the noise and the rising damp are those of FavelaTriplanarLitBroken.shader.
// Old wall tiles, drawn in world space: u along the wall (from the normal), v = world Y, _TileSize metres. Corners at whole multiples of the tile size start with a whole tile.
// Every tile has its own random numbers (hash of column, row and wall direction): tone, a plain replacement tile, a chipped corner, a tiny tilt. Fallen tiles come in loose groups from a slow noise over the
// tiles: they leave a flat bed of cement _TileDepth metres deeper, with the comb lines of the mortar. Lines thinner than a pixel fade to their average, so nothing sparkles far away.
Shader "Favela/TriplanarLitTiles"
{
    Properties
    {
        [MainTexture] _BaseMap ("Cement photo (tileable, sRGB)", 2D) = "white" {}
        [MainColor] _BaseColor ("Tile colour", Color) = (0.75, 0.75, 0.73, 1)
        _OtherColor ("Replacement tile colour", Color) = (0.45, 0.61, 0.68, 1)
        _LineColor ("Diamond line colour", Color) = (0.55, 0.47, 0.38, 1)
        _JointColor ("Joint colour", Color) = (0.42, 0.40, 0.38, 1)
        _CementColor ("Cement bed / photo average", Color) = (0.90, 0.93, 0.94, 1)
        _CementTileScale ("Cement photo tiles per meter", Float) = 1.1
        [Normal][NoScaleOffset] _BumpMap ("Cement normal", 2D) = "bump" {}
        _TileSize ("Tile (m)", Float) = 0.2
        _TileDepth ("Tile thickness (m)", Float) = 0.009
        _OtherShare ("Share of replacement tiles", Range(0, 0.3)) = 0.045
        _GoneThreshold ("Fallen tiles (higher = fewer)", Range(0.3, 1.2)) = 0.80
        _LineStrength ("Diamond line strength", Range(0, 1)) = 0.55
        _Smoothness ("Smoothness of the glaze", Range(0, 1)) = 0.40
        _DirtStrength ("Dirt in joints and runs", Range(0, 1)) = 0.55
        _DirtColor ("Dirt multiply colour", Color) = (0.62, 0.55, 0.46, 1)
        [NoScaleOffset] _GroundHeightMap ("Ground Height Map (R16, world XZ)", 2D) = "black" {}
        _GroundBounds ("Ground Map Bounds (minX, minZ, 1/sizeX, 1/sizeZ)", Vector) = (0, 0, 1, 1)
        _GroundHeightRange ("Ground Height Range (minY, maxY)", Vector) = (0, 0, 0, 0)
        _DampStrength ("Dirt at the foot", Range(0, 1)) = 0.5
        _DampHeight ("Height of the dirty foot (m)", Range(0, 2)) = 0.5
        _DampColor ("Foot dirt multiply colour", Color) = (0.42, 0.37, 0.30, 1)
        _MoldColor ("Mold multiply colour", Color) = (0.33, 0.36, 0.27, 1)
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "UniversalMaterialType" = "Lit" "IgnoreProjector" = "True" "Queue" = "Geometry" }
        LOD 300

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4 _BaseColor;
            half4 _OtherColor;
            half4 _LineColor;
            half4 _JointColor;
            half4 _CementColor;
            float _CementTileScale;
            float _TileSize;
            float _TileDepth;
            float _OtherShare;
            float _GoneThreshold;
            half _LineStrength;
            half _Smoothness;
            half _DirtStrength;
            half4 _DirtColor;
            float4 _GroundBounds;
            float4 _GroundHeightRange;
            half _DampStrength;
            float _DampHeight;
            half4 _DampColor;
            half4 _MoldColor;
            half _Cull;
        CBUFFER_END

        TEXTURE2D(_BaseMap);  SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap);  SAMPLER(sampler_BumpMap);
        TEXTURE2D(_GroundHeightMap); SAMPLER(sampler_GroundHeightMap);   // bilinear, clamp, no mips

""" + noise + ground + """        // ------------------------------------------------------------------ tiles
        // random numbers of one tile: x tone, y fallen, z replaced, w chipped
        float4 FavelaTileRandom(float2 cell, float wall)
        {
            float3 k = float3(cell.x, cell.y, wall) + 0.5;
            return float4(FavelaHash13(k + 11.0), FavelaHash13(k * 1.13 + 47.0), FavelaHash13(k + 83.0), FavelaHash13(k * 1.07 + 131.0));
        }

        bool FavelaTileGone(float2 cell, float wall, float r)
        {
            float3 k = float3(cell * 0.33, wall * 3.7);
            return FavelaValueNoise3(k + 5.3) * 0.68 + FavelaValueNoise3(k * 2.1 + 19.1) * 0.32 + (r - 0.5) * 0.24 > _GoneThreshold;
        }

        struct FavelaSurface { half3 albedo; half3 normalWS; half metallic; half smoothness; half occlusion; };

        FavelaSurface FavelaEvaluateSurface(float3 posWS, half3 vertexNormalWS, bool picture)
        {
            half3 n = normalize(vertexNormalWS); float hl = length(n.xz); bool side = hl > 0.6;
            float2 t2 = hl > 1e-4 ? float2(-n.z, n.x) / hl : float2(1, 0); float3 ddxP = ddx(posWS), ddyP = ddy(posWS); float px = length(fwidth(posWS)) * 0.7;
            float2 w = side ? float2(dot(posWS.xz, t2), posWS.y) : posWS.xz; float2 ax = side ? float2(dot(ddxP.xz, t2), ddxP.y) : ddxP.xz, ay = side ? float2(dot(ddyP.xz, t2), ddyP.y) : ddyP.xz;
            float3 tangent = side ? float3(t2.x, 0, t2.y) : float3(1, 0, 0), up = side ? float3(0, 1, 0) : float3(0, 0, 1); float wall = round(n.x * 7.0 + n.z * 13.0);
            FavelaSurface s = (FavelaSurface)0; float macro = FavelaValueNoise3(posWS * 0.22) * 0.65 + FavelaValueNoise3(posWS * 0.68 + 17.0) * 0.35;

            float S = _TileSize, q = px / S; float2 g = w / S, cell = floor(g), f = g - cell - 0.5; float a1 = abs(f.x), a2 = abs(f.y), ed = max(a1, a2);
            float4 r = FavelaTileRandom(cell, wall); bool gone = side && FavelaTileGone(cell, wall, r.y);
            // chipped corner: a triangle with an uneven side, down to the cement
            float2 cs = float2(r.x > 0.5 ? 1 : -1, r.z > 0.5 ? 1 : -1); float chipR = 0.07 + 0.16 * frac(r.w * 91.7), chipD = (0.5 - f.x * cs.x) + (0.5 - f.y * cs.y) * (0.6 + 0.8 * frac(r.w * 37.3)) + (FavelaValueNoise3(float3(w * 55.0, 3.0)) - 0.5) * 0.07;
            float aaq = max(0.006, q * 0.6); float chip = (r.w > 0.93 && !gone && side) ? 1.0 - smoothstep(-aaq, aaq, chipD - chipR) : 0.0;
            // joint, about 7 mm; its average once it is thinner than a pixel
            float wander = (FavelaValueNoise3(float3(w * 23.0, 9.0)) - 0.5) * 0.004, jl = 0.482 + wander; float joint = lerp(smoothstep(jl - max(0.004, q * 0.55), jl + max(0.004, q * 0.55), ed), 0.075, saturate(q * 9.0 - 0.8));
            float bed = max(gone ? 1.0 : 0.0, chip);

            // ---- the glazed tile
            half3 tile = _BaseColor.rgb * (half)(1.0 - 0.20 * r.x) * lerp(half3(1.02h, 1.0h, 0.96h), half3(0.97h, 1.0h, 1.03h), (half)frac(r.y * 53.0)); bool other = r.z < _OtherShare && !gone;
            float rad = abs(a1 + a2 - 0.36), line0 = lerp(1.0 - smoothstep(0.012, 0.012 + max(0.012, q * 1.2), rad), 0.10, saturate(q * 7.0 - 0.8)); half worn = (half)smoothstep(0.30, 0.62, FavelaValueNoise3(float3(w * 9.0, 21.0)) * 0.7 + 0.3 * FavelaValueNoise3(float3(w * 31.0, 27.0)));
            tile = lerp(tile, _LineColor.rgb, (half)line0 * _LineStrength * (0.55h + 0.45h * worn));
            if (other) tile = _OtherColor.rgb * (half)(0.82 + 0.36 * r.x);
            // fine crackle in the glaze and small worn spots, only close up
            half nearW = (half)saturate(1.5 - px / 0.0025); half speck = (half)smoothstep(0.70, 0.80, FavelaValueNoise3(float3(w * 140.0, 41.0)) * 0.6 + FavelaValueNoise3(float3(w * 47.0, 43.0)) * 0.4) * nearW;
            tile *= 1.0h - 0.22h * speck;
            // film of dirt: thicker towards the joints and the lower edge of a tile, and in runs over many tiles
            half film = (half)(smoothstep(0.30, 0.50, ed) * 0.40 + smoothstep(0.10, 0.50, -f.y) * 0.25) * (half)(0.35 + 0.95 * FavelaValueNoise3(float3(w * 6.0, 51.0))); half run = (half)(smoothstep(0.50, 0.85, FavelaValueNoise3(float3(w.x * 4.6, w.y * 0.45, 29.1))) * (0.45 + 0.55 * FavelaValueNoise3(float3(w.x * 1.1, w.y * 0.8, 47.3))));
            half dirt = saturate((film + run * 0.75h + (half)smoothstep(0.55, 0.85, FavelaValueNoise3(float3(w * 1.7, 61.0))) * 0.35h) * _DirtStrength); tile *= lerp(half3(1, 1, 1), _DirtColor.rgb, dirt);
            half glaze = _Smoothness * (1.0h - 0.75h * dirt) * (1.0h - 0.5h * speck);

            // ---- joints and the cement bed
            half3 jointC = _JointColor.rgb * (half)(0.62 + 0.70 * FavelaValueNoise3(float3(w * 7.0, 71.0)));
            float2 uvC = w * _CementTileScale + float2(0.1, 0.6); half3 photo = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, uvC, ax * _CementTileScale, ay * _CementTileScale).rgb; half3 tnC = UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, uvC, ax * _CementTileScale, ay * _CementTileScale), 1.1h);
            float comb = sin((w.y + (r.x - 0.5) * 0.35 * w.x + 0.006 * FavelaValueNoise3(float3(w * 14.0, 77.0))) * 6.2832 / 0.021), combW = saturate(1.4 - px / 0.006) * smoothstep(0.35, 0.60, FavelaValueNoise3(float3(w * 8.0, 81.0))); half3 cement = photo * _CementColor.rgb * (half)(0.80 + 0.36 * FavelaValueNoise3(posWS * 6.0 + 7.7)) * (half)(1.0 + 0.10 * comb * combW);

            half3 albedo = lerp(tile, jointC, (half)(joint * (gone ? 0.25 : 1.0))); half smooth = lerp(glaze, 0.06h, (half)joint); half occ = 1.0h - 0.25h * (half)joint; float2 slope = 0;
            // each tile sits a little differently: up to 0.5 degrees, and a rounded edge
            float nearT = saturate(1.5 - q * 14.0); if (bed < 0.5) { slope = (float2(frac(r.x * 77.1), frac(r.y * 31.7)) - 0.5) * 0.016 + sign(f) * float2(smoothstep(0.455, 0.480, a1), smoothstep(0.455, 0.480, a2)) * -0.35 * nearT * (1.0 - joint); }
            albedo = lerp(albedo, cement, (half)bed); smooth = lerp(smooth, 0.05h, (half)bed);
            if (bed > 0.0 && side)
            {
                // the tiles around a gap stand _TileDepth higher: shade under the upper and the side edges, light on the broken lower edge
                float cu = gone ? 1.0 : 0.0; float2 d = (0.5 - abs(f)) * S; float2 dir = float2(f.x > 0 ? 1 : -1, f.y > 0 ? 1 : -1); float reach = _TileDepth * 1.9; half shade = 0;
                if (cu > 0.5)
                {
                    float2 cx = cell + float2(dir.x, 0), cy = cell + float2(0, dir.y); bool hx = !FavelaTileGone(cx, wall, FavelaTileRandom(cx, wall).y), hy = !FavelaTileGone(cy, wall, FavelaTileRandom(cy, wall).y);
                    if (hx) { shade = max(shade, (half)(0.45 * (1.0 - smoothstep(0.0, reach, d.x)))); slope.x += dir.x * 0.7 * (1.0 - smoothstep(0.0, 0.005 + px, d.x)) * nearT; }
                    if (hy) { shade = max(shade, (half)((dir.y > 0 ? 0.70 : 0.18) * (1.0 - smoothstep(0.0, dir.y > 0 ? reach * 1.5 : reach, d.y)))); slope.y += dir.y * 0.7 * (1.0 - smoothstep(0.0, 0.005 + px, d.y)) * nearT; }
                }
                else shade = 0.45h * (half)(chip * (1.0 - smoothstep(0.0, 0.09, chipR - chipD)));
                albedo *= 1.0h - shade * (half)saturate(1.3 - px / 0.03); occ *= 1.0h - 0.35h * shade; slope += tnC.xy / max(tnC.z, 0.2h) * -1.0 * bed + float2(0, cos((w.y + (r.x - 0.5) * 0.35 * w.x) * 6.2832 / 0.021) * 0.20 * combW * cu);
            }
            if (!side) { albedo = cement; smooth = 0.05h; occ = 1.0h; slope = 0; }      // window heads and edges

            albedo *= 1.0h + ((half)macro - 0.5h) * 0.16h;
            // dirt at the foot, measured from the real ground, as on the plaster
            if (_DampStrength > 0.0h && side)
            {
                float hGround = posWS.y - FavelaGroundY(posWS); float edgeN = FavelaFbm3(float3(posWS.x, 0.0, posWS.z) * 0.9 + 3.1), edgeA = FavelaValueNoise3(float3(w.x * 1.7, 0.0, 19.0)); float edge = max(_DampHeight * (0.45 + 1.1 * edgeN) * (0.7 + 0.6 * edgeA), 0.05), fringe = (FavelaFbm3(float3(w.x * 3.2, posWS.y * 2.2, 61.0)) - 0.5) * 0.6 * _DampHeight, t = (hGround - fringe) / edge;
                half body = (half)((1.0 - smoothstep(0.45, 1.0, t)) * lerp(1.0, 0.65, saturate(t))) * (half)(0.6 + 0.4 * FavelaValueNoise3(posWS * 3.7 + 5.0)); half splash = (half)((1.0 - smoothstep(0.0, 0.25, hGround)) * (0.55 + 0.45 * FavelaValueNoise3(posWS * 9.0)));
                half amount = saturate((body * (0.55h + 0.45h * (half)max(joint, bed)) + splash * 0.50h) * _DampStrength) * (half)smoothstep(-2.2, -1.2, hGround); half mold = (half)smoothstep(0.5, 0.72, FavelaFbm3(posWS * 1.7 + 17.0));
                albedo *= lerp(half3(1, 1, 1), lerp(_DampColor.rgb, _MoldColor.rgb, mold), amount); smooth *= 1.0h - 0.8h * amount;
            }
            s.albedo = saturate(albedo); s.normalWS = normalize(n - (half3)(tangent * slope.x + up * slope.y)); s.metallic = 0.0h; s.smoothness = saturate(smooth); s.occlusion = occ; return s;
        }
""" + passes
write("FavelaTriplanarLitTiles", t)
