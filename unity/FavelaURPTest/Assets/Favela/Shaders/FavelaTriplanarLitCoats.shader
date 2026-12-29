// Favela/TriplanarLitCoats - A-SCENE1-LANE-04. Written by verification/A-SCENE1-LANE-04/scripts/make_shaders.py from FavelaTriplanarLitBroken.shader; same passes, projection, broken plaster and weathering (see there). What is new:
//   - _CoatStrength 1: an older coat of paint (_CoatColor) shows where the new one came off. Its field is the peel field of the broken plaster at another place and scale (_CoatScale, _CoatThreshold), with the fine noise and the grain of the shared break maps on the edge.
//   - _ReachStrength 1: the paint ends at _ReachY, as high as an arm with a roller reaches; bare cement (_ReachColor) above. Every roller stroke (_ReachStroke metres wide) stops at its own height and gets thin before it ends.
//   - everything is taken at world coordinates, so nothing repeats on a wall. Fallen plaster lies over both.
Shader "Favela/TriplanarLitCoats"
{
    Properties
    {
        [MainTexture] _BaseMap ("Base Map (tileable, sRGB)", 2D) = "white" {}
        [MainColor] _BaseColor ("Base Tint", Color) = (1, 1, 1, 1)
        [Normal][NoScaleOffset] _BumpMap ("Normal Map (OpenGL +Y)", 2D) = "bump" {}
        _BumpScale ("Normal Strength", Range(0, 2)) = 1
        [NoScaleOffset] _RoughMap ("Roughness (R, linear)", 2D) = "white" {}
        _Smoothness ("Smoothness (x (1 - Roughness))", Range(0, 1)) = 1

        [Header(Projection)]
        _TileScale ("Tiles per meter (U, V)", Vector) = (1, 1, 0, 0)
        _TopTileScale ("Tiles per meter on up/down faces (U, V)", Vector) = (1, 1, 0, 0)
        _TileOffset ("Tile offset (sides UV, top UV)", Vector) = (0, 0, 0, 0)
        _TriplanarSharpness ("Projection Blend Sharpness", Range(1, 32)) = 8
        [Toggle(_WALL_ALIGNED)] _WallAligned ("Wall-aligned side projection (flat architecture)", Float) = 1

        [Header(Macro Variation)]
        _MacroVariationStrength ("Macro Tone Variation", Range(0, 0.4)) = 0.06
        _MacroScale ("Macro Frequency (1/m)", Range(0.01, 2)) = 0.18
        _MacroRoughnessVariation ("Macro Roughness Variation", Range(0, 0.4)) = 0.08

        [Header(Weathering)]
        _WeatheringStrength ("Runoff / Underside Grime", Range(0, 1)) = 0.25
        _WeatheringColor ("Grime Multiply Color", Color) = (0.70, 0.62, 0.52, 1)
        _StreakScale ("Streak frequency (along wall 1/m, vertical 1/m)", Vector) = (1.6, 0.22, 0, 0)
        _TopWearStrength ("Up-facing Dust / Sun-bleach", Range(0, 1)) = 0.2
        _TopWearColor ("Dust / Bleach Color", Color) = (0.80, 0.76, 0.68, 1)

        [Header(Revision 1 Plaster Weathering Themes)]
        _SmoothnessMax ("Smoothness Cap (matte plaster)", Range(0, 1)) = 1
        _SunFade ("Sun-fade / Dust (desaturate + lift)", Range(0, 1)) = 0
        [NoScaleOffset] _GroundHeightMap ("Ground Height Map (R16, world XZ)", 2D) = "black" {}
        _GroundBounds ("Ground Map Bounds (minX, minZ, 1/sizeX, 1/sizeZ)", Vector) = (0, 0, 1, 1)
        _GroundHeightRange ("Ground Height Range (minY, maxY)", Vector) = (0, 0, 0, 0)
        _DampStrength ("Rising Damp / Mud / Mold Strength", Range(0, 1)) = 0
        _DampHeight ("Rising Damp Height (m)", Range(0, 2)) = 0.5
        _DampColor ("Damp / Earth Multiply Color", Color) = (0.50, 0.44, 0.36, 1)
        _MoldColor ("Mold Multiply Color", Color) = (0.40, 0.42, 0.33, 1)
        _PeelStrength ("Peeling Plaster Strength (0 = off)", Range(0, 1)) = 0
        _PeelThreshold ("Peeling Threshold (FBM cut; higher = sparser)", Range(0.5, 0.9)) = 0.75
        _PeelScale ("Peeling Frequency (1/m)", Range(0.1, 2)) = 0.55
        _PeelBand ("Colour band (top Y, threshold below, fade m, -)", Vector) = (-1000, 0.75, 0.22, 0)
        _PeelChips ("Chip sizes (m, m)", Vector) = (0.045, 0.016, 0, 0)
        _PeelDepth ("Depth paint-cement, cement-brick (m)", Vector) = (0.004, 0.009, 0, 0)
        _PeelMortarColor ("Cement Color / photo average", Color) = (0.90, 0.93, 0.94, 1)
        _CementTileScale ("Cement tiles per meter", Float) = 1.1
        [NoScaleOffset] _BreakNoise ("Fine noise of the edge (R, linear, tiling)", 2D) = "gray" {}
        [NoScaleOffset] _BreakCells ("Points of the chip grids (RG), grain (B), linear, no mips", 2D) = "gray" {}
        _BreakMaps ("Fine noise periods per meter (outline, grain), cells, pixels of the noise", Vector) = (0.1736111, 2.7777778, 512, 1536)
        [NoScaleOffset] _PeelBrickMap ("Revealed Brick Base Map", 2D) = "white" {}
        [Normal][NoScaleOffset] _PeelBrickNormal ("Revealed Brick Normal", 2D) = "bump" {}
        _PeelBrickTile ("Revealed Brick Tiles per meter (U, V)", Vector) = (0.81967, 0.81301, 0, 0)
        _StreakStrength ("Rain Runoff Streaks", Range(0, 1)) = 0
        [Header(Coats of paint)]
        _CoatStrength ("Older coat shows (0 = off)", Range(0, 1)) = 0
        _CoatColor ("Older coat / photo average", Color) = (1, 0.8, 0.8, 1)
        _CoatScale ("Older coat frequency (1/m)", Range(0.1, 3)) = 1.6
        _CoatThreshold ("Older coat threshold (higher = sparser)", Range(0.5, 0.9)) = 0.69
        _ReachStrength ("Paint ends at arm's reach (0 = off)", Range(0, 1)) = 0
        _ReachY ("Mean height of the roller edge (world Y)", Float) = 7.3
        _ReachStroke ("Width of a roller stroke (m)", Range(0.05, 0.5)) = 0.19
        _ReachColor ("Bare cement / photo average", Color) = (0.9, 0.93, 0.94, 1)
        _StreakColor ("Streak Multiply Color", Color) = (0.58, 0.53, 0.47, 1)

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
            half _BumpScale;
            half _Smoothness;
            float4 _TileScale;
            float4 _TopTileScale;
            float4 _TileOffset;
            half _TriplanarSharpness;
            half _WallAligned;
            half _MacroVariationStrength;
            float _MacroScale;
            half _MacroRoughnessVariation;
            half _WeatheringStrength;
            half4 _WeatheringColor;
            float4 _StreakScale;
            half _TopWearStrength;
            half4 _TopWearColor;
            half _SmoothnessMax;
            half _SunFade;
            float4 _GroundBounds;
            float4 _GroundHeightRange;
            half _DampStrength;
            float _DampHeight;
            half4 _DampColor;
            half4 _MoldColor;
            half _PeelStrength;
            float _PeelThreshold;
            float _PeelScale;
            float4 _PeelBand;
            float4 _PeelChips;
            float4 _PeelDepth;
            float _CementTileScale;
            float4 _BreakMaps;
            half4 _PeelMortarColor;
            float4 _PeelBrickTile;
            half _StreakStrength;
            half _CoatStrength;
            half4 _CoatColor;
            float _CoatScale;
            float _CoatThreshold;
            half _ReachStrength;
            float _ReachY;
            float _ReachStroke;
            half4 _ReachColor;
            half4 _StreakColor;
            half _Cull;
        CBUFFER_END

        TEXTURE2D(_BaseMap);  SAMPLER(sampler_BaseMap);
        TEXTURE2D(_BumpMap);  SAMPLER(sampler_BumpMap);
        TEXTURE2D(_RoughMap); SAMPLER(sampler_RoughMap);
        TEXTURE2D(_BreakNoise); SAMPLER(sampler_BreakNoise);   // repeat, trilinear
        TEXTURE2D(_BreakCells);                               // points with sampler_PointRepeat, grain with sampler_LinearRepeat
        TEXTURE2D(_GroundHeightMap); SAMPLER(sampler_GroundHeightMap);   // bilinear, clamp, no mips
        TEXTURE2D(_PeelBrickMap);    TEXTURE2D(_PeelBrickNormal);         // sampled with sampler_BaseMap / sampler_BumpMap (repeat, trilinear)

        // ------------------------------------------------------------------ procedural noise (hash without sin: stable on all GPUs)
        float FavelaHash13(float3 p3)
        {
            p3 = frac(p3 * 0.1031);
            p3 += dot(p3, p3.zyx + 31.32);
            return frac((p3.x + p3.y) * p3.z);
        }

        float FavelaValueNoise3(float3 x)
        {
            float3 i = floor(x);
            float3 f = frac(x);
            f = f * f * (3.0 - 2.0 * f);
            float n000 = FavelaHash13(i);
            float n100 = FavelaHash13(i + float3(1, 0, 0));
            float n010 = FavelaHash13(i + float3(0, 1, 0));
            float n110 = FavelaHash13(i + float3(1, 1, 0));
            float n001 = FavelaHash13(i + float3(0, 0, 1));
            float n101 = FavelaHash13(i + float3(1, 0, 1));
            float n011 = FavelaHash13(i + float3(0, 1, 1));
            float n111 = FavelaHash13(i + float3(1, 1, 1));
            return lerp(lerp(lerp(n000, n100, f.x), lerp(n010, n110, f.x), f.y),
                        lerp(lerp(n001, n101, f.x), lerp(n011, n111, f.x), f.y), f.z);
        }

        // 4-octave FBM of the value noise above, normalised to ~[0, 1] (mean 0.5). Calibrated on the CPU by
        // verification/A-STAGEB-MAT-01/scripts/peel_coverage_calibration.js (same hash, same octaves) -> _PeelThreshold per coverage.
        float FavelaFbm3(float3 x)
        {
            return (0.5 * FavelaValueNoise3(x) + 0.25 * FavelaValueNoise3(x * 2.03 + 5.1)
                  + 0.125 * FavelaValueNoise3(x * 4.01 + 11.7) + 0.0625 * FavelaValueNoise3(x * 8.07 + 23.3)) / 0.9375;
        }

        // Peeling-plaster field: domain-warped FBM in world space plus a very-low-frequency "zone" term, so patches are sparse, organic,
        // never repeat, and cluster on some walls more than others. Coverage = P(field > _PeelThreshold).
        float FavelaPeelFieldAt(float3 posWS, float scale)
        {
            float3 x = posWS * scale;
            float3 warp = float3(FavelaValueNoise3(x * 0.5 + 40.2), FavelaValueNoise3(x * 0.5 + 71.9), FavelaValueNoise3(x * 0.5 + 13.4)) - 0.5;
            x += warp * 1.2;
            float zone = FavelaValueNoise3(posWS * 0.07 + 91.7);
            return FavelaFbm3(x) + (zone - 0.5) * 0.18;
        }
        float FavelaPeelField(float3 posWS) { return FavelaPeelFieldAt(posWS, _PeelScale); }

        // Real ground Y under world XZ (R7 terrain / road / stair-platform colliders only, baked by the Stage B2 builder into T_B2_GroundHeightMap).
        float FavelaGroundY(float3 posWS)
        {
            float2 uv = saturate((posWS.xz - _GroundBounds.xy) * _GroundBounds.zw);
            float h01 = SAMPLE_TEXTURE2D_LOD(_GroundHeightMap, sampler_GroundHeightMap, uv, 0).r;
            return lerp(_GroundHeightRange.x, _GroundHeightRange.y, h01);
        }

        // ------------------------------------------------------------------ projection
        struct FavelaProjection
        {
            float2 uvSide;  float2 dxSide; float2 dySide;   // wall-aligned side projection
            float3 tangentSide;                              // world tangent along +u on side faces
            float2 uvX, uvY, uvZ;                            // triplanar
            float2 dxX, dyX, dxY, dyY, dxZ, dyZ;
            float2 uvTop; float2 dxTop; float2 dyTop;
            half3 w;                                          // weights: wall-aligned uses (side, top, 0); triplanar uses (x, y, z)
            half3 axisSign;
            float hAlong;                                     // horizontal coordinate along the face (m), for streaks
        };

        FavelaProjection FavelaProject(float3 posWS, half3 n)
        {
            FavelaProjection p = (FavelaProjection)0;
            float3 dpdx = ddx(posWS);
            float3 dpdy = ddy(posWS);
            half3 an = abs(n);
            p.axisSign = half3(n.x < 0 ? -1 : 1, n.y < 0 ? -1 : 1, n.z < 0 ? -1 : 1);
            float2 sT = _TileScale.xy;
            float2 sTop = _TopTileScale.xy;

            // top / bottom (shared by both modes): u = x, v = z
            p.uvTop = posWS.xz * sTop + _TileOffset.zw;
            p.dxTop = dpdx.xz * sTop; p.dyTop = dpdy.xz * sTop;

            #if defined(_WALL_ALIGNED)
                float hl = length(n.xz);
                float2 t2 = hl > 1e-4 ? float2(-n.z, n.x) / hl : float2(1, 0);
                p.tangentSide = float3(t2.x, 0, t2.y);
                p.hAlong = dot(posWS.xz, t2);
                p.uvSide = float2(p.hAlong, posWS.y) * sT + _TileOffset.xy;
                p.dxSide = float2(dot(dpdx.xz, t2), dpdx.y) * sT;
                p.dySide = float2(dot(dpdy.xz, t2), dpdy.y) * sT;
                half wS = pow(saturate(hl), _TriplanarSharpness);
                half wT = pow(an.y, _TriplanarSharpness);
                half sum = max(wS + wT, 1e-4);
                p.w = half3(wS / sum, wT / sum, 0);
            #else
                // X face: (z, y), Y face: (x, z), Z face: (x, y); flip u on negative faces so the texture is never mirrored
                p.uvX = float2(posWS.z * p.axisSign.x, posWS.y) * sT + _TileOffset.xy;
                p.dxX = float2(dpdx.z * p.axisSign.x, dpdx.y) * sT; p.dyX = float2(dpdy.z * p.axisSign.x, dpdy.y) * sT;
                p.uvY = float2(posWS.x * p.axisSign.y, posWS.z) * sTop + _TileOffset.zw;
                p.dxY = float2(dpdx.x * p.axisSign.y, dpdx.z) * sTop; p.dyY = float2(dpdy.x * p.axisSign.y, dpdy.z) * sTop;
                p.uvZ = float2(-posWS.x * p.axisSign.z, posWS.y) * sT + _TileOffset.xy;
                p.dxZ = float2(-dpdx.x * p.axisSign.z, dpdx.y) * sT; p.dyZ = float2(-dpdy.x * p.axisSign.z, dpdy.y) * sT;
                half3 w = pow(an, _TriplanarSharpness);
                p.w = w / max(dot(w, 1.0h), 1e-4);
                p.hAlong = an.x > an.z ? posWS.z : posWS.x;
            #endif
            return p;
        }

        half3 FavelaUnpackNormal(float2 uv, float2 dx, float2 dy)
        {
            half4 packed = SAMPLE_TEXTURE2D_GRAD(_BumpMap, sampler_BumpMap, uv, dx, dy);
            return UnpackNormalScale(packed, _BumpScale);
        }

        half3 FavelaNormalWS(FavelaProjection p, half3 n)
        {
            #if defined(_WALL_ALIGNED)
                half3 nS = n, nT = n;
                if (p.w.x > 0.001h)
                {
                    half3 tn = FavelaUnpackNormal(p.uvSide, p.dxSide, p.dySide);
                    nS = normalize(p.tangentSide * tn.x + half3(0, 1, 0) * tn.y + n * tn.z);
                }
                if (p.w.y > 0.001h)
                {
                    half3 tn = FavelaUnpackNormal(p.uvTop, p.dxTop, p.dyTop);
                    nT = normalize(half3(1, 0, 0) * tn.x + half3(0, 0, 1) * tn.y + n * tn.z);
                }
                return normalize(nS * p.w.x + nT * p.w.y);
            #else
                // whiteout blend (Golus, "Normal Mapping for a Triplanar Shader") with the u flips applied in FavelaProject
                half3 tnX = FavelaUnpackNormal(p.uvX, p.dxX, p.dyX);
                half3 tnY = FavelaUnpackNormal(p.uvY, p.dxY, p.dyY);
                half3 tnZ = FavelaUnpackNormal(p.uvZ, p.dxZ, p.dyZ);
                tnX.x *= p.axisSign.x; tnY.x *= p.axisSign.y; tnZ.x *= -p.axisSign.z;
                tnX = half3(tnX.xy + n.zy, abs(tnX.z) * n.x);
                tnY = half3(tnY.xy + n.xz, abs(tnY.z) * n.y);
                tnZ = half3(tnZ.xy + n.xy, abs(tnZ.z) * n.z);
                return normalize(tnX.zyx * p.w.x + tnY.xzy * p.w.y + tnZ.xyz * p.w.z);
            #endif
        }

        half4 FavelaSample(TEXTURE2D_PARAM(tex, smp), FavelaProjection p)
        {
            #if defined(_WALL_ALIGNED)
                half4 c = 0;
                if (p.w.x > 0.001h) c += SAMPLE_TEXTURE2D_GRAD(tex, smp, p.uvSide, p.dxSide, p.dySide) * p.w.x;
                if (p.w.y > 0.001h) c += SAMPLE_TEXTURE2D_GRAD(tex, smp, p.uvTop, p.dxTop, p.dyTop) * p.w.y;
                return c;
            #else
                return SAMPLE_TEXTURE2D_GRAD(tex, smp, p.uvX, p.dxX, p.dyX) * p.w.x
                     + SAMPLE_TEXTURE2D_GRAD(tex, smp, p.uvY, p.dxY, p.dyY) * p.w.y
                     + SAMPLE_TEXTURE2D_GRAD(tex, smp, p.uvZ, p.dxZ, p.dyZ) * p.w.z;
            #endif
        }

        // ------------------------------------------------------------------ broken plaster
        // Around one pixel the slow field is a plane (value + gradient). Places on the wall: (metres along the wall, world Y).
        struct FavelaBreak { float2 wall0; float f0; float2 grad; float k; float px; float n1; float n2; float lod; float2 big[9]; float2 small[9]; };

        float FavelaBreakNoise(float2 uv, float lod) { return SAMPLE_TEXTURE2D_LOD(_BreakNoise, sampler_BreakNoise, uv, lod).r - 0.5; }

        float FavelaBreakField(FavelaBreak b, float2 w)
        {
            return b.f0 + dot(b.grad, w - b.wall0) + FavelaBreakNoise(w * _BreakMaps.x, b.lod) * 0.035 * b.k;
        }

        // the nine points around w of a jittered grid with cell size c
        void FavelaChipPoints(float2 w, float c, float2 shift, out float2 p[9])
        {
            float2 i0 = floor(w / c);
            [unroll] for (int n = 0; n < 9; n++)
            {
                float2 i = i0 + float2(n % 3 - 1, n / 3 - 1);
                p[n] = (i + SAMPLE_TEXTURE2D_LOD(_BreakCells, sampler_PointRepeat, (i + 0.5 + shift) / _BreakMaps.z, 0).rg) * c;
            }
        }

        float2 FavelaNearest(float2 w, float2 p[9])
        {
            float2 best = p[0]; float d = 1e3;
            [unroll] for (int n = 0; n < 9; n++) { float2 r = p[n] - w; float e = dot(r, r); best = e < d ? p[n] : best; d = min(d, e); }
            return best;
        }

        // x: plaster gone, y: cement gone too
        float2 FavelaLayers(FavelaBreak b, float2 w)
        {
            float cutAt = lerp(_PeelThreshold, _PeelBand.y, saturate((_PeelBand.x + 0.02 - w.y) / _PeelBand.z));
            float l = FavelaBreakField(b, w);
            float c1 = l, c2 = l;
            if (b.n1 > 0.0) c1 = lerp(l, FavelaBreakField(b, FavelaNearest(w, b.big)), b.n1);
            if (b.n2 > 0.0) c2 = lerp(l, FavelaBreakField(b, FavelaNearest(w, b.small)), b.n2);
            float g = (SAMPLE_TEXTURE2D_LOD(_BreakCells, sampler_LinearRepeat, w * _BreakMaps.y, 0).b - 0.5) * 0.012 * b.n2 - cutAt;
            float s = clamp(b.px * 0.5, 0.0008, 0.02);
            float un = smoothstep(-s, s, 0.45 * c1 + 0.30 * c2 + 0.25 * l + g + 0.010 * b.k);
            return float2(un, un * smoothstep(-s, s, 0.55 * c1 + 0.15 * c2 + 0.30 * l + g - 0.012 * b.k));
        }

        struct FavelaSurface { half3 albedo; half3 normalWS; half metallic; half smoothness; half occlusion; };

        FavelaSurface FavelaEvaluateSurface(float3 posWS, half3 vertexNormalWS, bool picture)
        {
            half3 n = normalize(vertexNormalWS);
            FavelaProjection p = FavelaProject(posWS, n);
            FavelaSurface s;
            half4 base = FavelaSample(TEXTURE2D_ARGS(_BaseMap, sampler_BaseMap), p);
            half rough = FavelaSample(TEXTURE2D_ARGS(_RoughMap, sampler_RoughMap), p).r;
            half3 nW = FavelaNormalWS(p, n);
            half3 albedo = base.rgb * _BaseColor.rgb;
            half smooth = (1.0h - rough) * _Smoothness;
            half occ = 1.0h;
            float3 ddxP = ddx(posWS), ddyP = ddy(posWS);
            float pixelWS = length(fwidth(posWS));   // world size of one pixel (derivatives kept outside all branches)

            // coats of paint, before all weathering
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
            float3 mp = posWS * _MacroScale;
            half macro = (half)(FavelaValueNoise3(mp) * 0.65 + FavelaValueNoise3(mp * 3.1 + 17.0) * 0.35);   // ~[0, 1]
            half m = macro * 2.0h - 1.0h;
            albedo *= 1.0h + m * _MacroVariationStrength;
            albedo *= lerp(half3(1.0h, 1.0h, 1.0h), half3(1.015h, 1.0h, 0.975h), saturate(m) * _MacroVariationStrength * 4.0h);   // slight warm drift
            smooth = saturate(smooth * (1.0h - m * _MacroRoughnessVariation));

            // Revision 1: sun-faded, dusty matte paint (desaturate toward a warm dusty luminance and lift slightly)
            half lum = dot(albedo, half3(0.2126h, 0.7152h, 0.0722h));
            albedo = lerp(albedo, lum * half3(1.05h, 1.0h, 0.92h) + 0.035h, _SunFade * (0.75h + 0.5h * macro));

            half side = saturate(1.0h - abs(n.y) * 1.4h);   // vertical faces
            float hGround = 1.0e4;                          // height above the real ground (R7 terrain / roads / stair platforms)
            if (_DampStrength + _StreakStrength > 0.0h) hGround = posWS.y - FavelaGroundY(posWS);

            // fallen plaster: paint, grey cement, brick (wall-aligned plaster only)
            #if defined(_WALL_ALIGNED)
            float peel = FavelaPeelField(posWS), peelX = ddx(peel), peelY = ddy(peel);      // derivatives kept outside all branches
            if (_PeelStrength > 0.0h && p.w.x > 0.5h)
            {
                FavelaBreak b = (FavelaBreak)0; b.wall0 = float2(p.hAlong, posWS.y); b.k = _PeelScale / 1.23; b.px = pixelWS * 0.7; b.f0 = peel;
                float cutAt = lerp(_PeelThreshold, _PeelBand.y, saturate((_PeelBand.x + 0.02 - posWS.y) / _PeelBand.z));
                float reach = 0.075 * b.k + b.px;
                if (b.f0 > cutAt - reach)
                {
                    half wallW = saturate((p.w.x - 0.5h) * 2.0h) * _PeelStrength;
                    half2 lay = half2(1, 1); half shade = 1.0h; float2 slope = 0;
                    if (b.f0 < cutAt + reach)      // perhaps close to an edge
                    {
                        lay = b.f0 > cutAt ? 1.0h : 0.0h;
                        float2 ax = float2(dot(ddxP.xz, p.tangentSide.xz), ddxP.y), ay = float2(dot(ddyP.xz, p.tangentSide.xz), ddyP.y); float det = ax.x * ay.y - ax.y * ay.x;
                        b.grad = clamp(float2(peelX * ay.y - peelY * ax.y, peelY * ax.x - peelX * ay.x) / (abs(det) > 1e-12 ? det : 1e-12), -3.0 * b.k, 3.0 * b.k);
                        // the farthest a chip, the fine noise and the two offsets can carry the edge away from the slow field
                        reach = min(reach, length(b.grad) * (0.6 * _PeelChips.x + b.px) + 0.030 * b.k + 0.006 + min(b.px * 0.5, 0.02));
                        if (abs(b.f0 - cutAt) < reach)
                        {
                            float2 w = b.wall0; float e = max(0.0035, b.px), near = saturate(1.6 - b.px / 0.010);
                            b.n1 = saturate(2.0 - 3.0 * b.px / _PeelChips.x); b.n2 = saturate(2.0 - 3.0 * b.px / _PeelChips.y);   // a chip smaller than a pixel is not drawn
                            b.lod = max(0.0, log2(b.px * _BreakMaps.x * _BreakMaps.w) - 1.0);
                            if (b.n1 > 0.0) FavelaChipPoints(w, _PeelChips.x, 0.0, b.big);
                            if (b.n2 > 0.0) FavelaChipPoints(w + float2(0, 0.7 * min(e, 0.006)), _PeelChips.y, float2(211, 97), b.small);
                            // the picture of the edge: four samples inside the pixel
                            float2 C;
                            if (!picture) C = FavelaLayers(b, w);
                            else C = 0.25 * (FavelaLayers(b, w + 0.125 * ax + 0.375 * ay) + FavelaLayers(b, w - 0.125 * ax - 0.375 * ay) + FavelaLayers(b, w + 0.375 * ax - 0.125 * ay) + FavelaLayers(b, w - 0.375 * ax + 0.125 * ay));
                            lay = (half2)C;
                            if (near > 0.0)
                            {
                                float2 L = FavelaLayers(b, w - float2(e, 0)), R = FavelaLayers(b, w + float2(e, 0)), D = FavelaLayers(b, w - float2(0, e)), U = FavelaLayers(b, w + float2(0, e)), U2 = FavelaLayers(b, w + float2(0, 2.4 * e));
                                float2 dep = _PeelDepth.xy;
                                float hC = -dot(C, dep), hL = -dot(L, dep), hR = -dot(R, dep), hU = -dot(U, dep), hD = -dot(D, dep), hU2 = -dot(U2, dep);
                                slope = float2(hR - hL, hU - hD) / (2.0 * e) * near;
                                float around = (hL + hR + hD + 2.0 * hU + 2.0 * hU2) / 7.0;
                                shade = (half)(1.0 - saturate((around - hC) / _PeelDepth.y) * 0.62 * near);      // contact shade, stronger under the upper lip
                            }
                        }
                    }
                    lay *= wallW;
                    float2 ratio = _PeelBrickTile.xy / max(_TileScale.xy, 1e-5);         // same wall-aligned UV, Home V10.1 brick scale
                    float2 uvW = p.uvSide - _TileOffset.xy, uvB = uvW * ratio, dxB = p.dxSide * ratio, dyB = p.dySide * ratio;
                    half3 brick = SAMPLE_TEXTURE2D_GRAD(_PeelBrickMap, sampler_BaseMap, uvB, dxB, dyB).rgb;
                    half3 tnB = UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(_PeelBrickNormal, sampler_BumpMap, uvB, dxB, dyB), 1.0h);
                    half3 nBrick = normalize(p.tangentSide * tnB.x + half3(0, 1, 0) * tnB.y + n * tnB.z);
                    float cs = _CementTileScale / max(_TileScale.x, 1e-5);
                    half3 cement = SAMPLE_TEXTURE2D_GRAD(_BaseMap, sampler_BaseMap, uvW * cs + float2(0.1, 0.6), p.dxSide * cs, p.dySide * cs).rgb * _PeelMortarColor.rgb * (0.86h + 0.28h * (half)FavelaValueNoise3(posWS * 6.0 + 7.7));
                    brick = lerp(brick, half3(0.355h, 0.342h, 0.307h), 0.15h);   // dusty

                    albedo = lerp(lerp(albedo, cement, lay.x), brick, lay.y) * shade;
                    smooth = lerp(lerp(smooth, 0.05h, lay.x), 0.09h, lay.y);
                    occ *= 1.0h - 0.14h * lay.y;
                    nW = normalize(lerp(nW, nBrick, lay.y));
                    slope = clamp(slope, -0.8, 0.8) * wallW;
                    nW = normalize(nW - (half3)(p.tangentSide * slope.x + float3(0, 1, 0) * slope.y));
                }
            }
            #endif

            // vertical runoff streaks on side faces + underside grime
            float sv = FavelaValueNoise3(float3(p.hAlong * _StreakScale.x, posWS.y * _StreakScale.y, 3.7));
            float sb = FavelaValueNoise3(float3(p.hAlong * _StreakScale.x * 0.37, posWS.y * 0.6, 11.3));
            half streak = (half)(smoothstep(0.52, 0.86, sv) * (0.55 + 0.45 * sb));
            half under = saturate(-n.y);
            half grime = saturate((streak * side + under * 0.3h) * _WeatheringStrength * (0.75h + 0.5h * macro));
            albedo *= lerp(half3(1.0h, 1.0h, 1.0h), _WeatheringColor.rgb, grime);
            smooth *= 1.0h - 0.35h * grime;

            // Revision 1: thin vertical rain-runoff trails (high frequency along the wall, low frequency vertically), strongest on upper walls
            if (_StreakStrength > 0.0h)
            {
                float trail = FavelaValueNoise3(float3(p.hAlong * 3.5, posWS.y * 0.35, 29.1));
                float len = FavelaValueNoise3(float3(p.hAlong * 0.6, posWS.y * 0.5, 47.3));
                half thin = (half)(smoothstep(0.56, 0.86, trail) * smoothstep(0.30, 0.70, len));
                half st = saturate(thin * (half)smoothstep(0.6, 2.6, hGround) * side * _StreakStrength);
                albedo *= lerp(half3(1.0h, 1.0h, 1.0h), _StreakColor.rgb, st);
                smooth *= 1.0h - 0.3h * st;
            }

            // Revision 1: slope-following rising damp / mud splash / mold from the real ground (vertical faces only, so slabs and ceilings never get it)
            if (_DampStrength > 0.0h)
            {
                // band top varies by world XZ (along the slope, per wall) and along the wall; ragged capillary fringe on top
                float edgeN = FavelaFbm3(float3(posWS.x, 0.0, posWS.z) * 0.9 + 3.1);
                float edgeA = FavelaValueNoise3(float3(p.hAlong * 1.7, 0.0, 19.0));
                float edge = max(_DampHeight * (0.45 + 1.1 * edgeN) * (0.7 + 0.6 * edgeA), 0.05);
                float fringe = (FavelaFbm3(float3(p.hAlong * 3.2, posWS.y * 2.2, 61.0)) - 0.5) * 0.6 * _DampHeight;
                float t = (hGround - fringe) / edge;
                half blot = (half)(0.65 + 0.35 * FavelaValueNoise3(posWS * 3.7 + 5.0));                     // mottled, not a flat band
                half body = (half)((1.0 - smoothstep(0.55, 1.0, t)) * lerp(1.0, 0.7, saturate(t))) * blot;
                half tide = (half)(smoothstep(0.75, 0.95, t) * (1.0 - smoothstep(0.95, 1.1, t)));
                half splash = (half)((1.0 - smoothstep(0.0, 0.25, hGround)) * (0.55 + 0.45 * FavelaValueNoise3(posWS * 9.0)));
                half below = (half)smoothstep(-2.2, -1.2, hGround);   // fades only far below the ground envelope
                half dampAmt = saturate((body * 0.95h + splash * 0.45h + tide * 0.15h) * _DampStrength * side * below);
                half mold = (half)smoothstep(0.5, 0.72, FavelaFbm3(posWS * 1.7 + 17.0));
                albedo *= lerp(half3(1.0h, 1.0h, 1.0h), lerp(_DampColor.rgb, _MoldColor.rgb, mold), dampAmt);
                smooth *= 1.0h - 0.55h * dampAmt;
                occ *= 1.0h - 0.10h * dampAmt;
            }

            // up-facing dust / sun-bleach
            half up = saturate((n.y - 0.7h) / 0.3h);
            half wear = up * _TopWearStrength * (0.55h + 0.45h * macro);
            albedo = lerp(albedo, _TopWearColor.rgb * (0.9h + 0.2h * macro), wear);
            smooth *= 1.0h - 0.4h * wear;

            s.albedo = saturate(albedo);
            s.normalWS = nW;
            s.metallic = 0.0h;
            s.smoothness = min(saturate(smooth), _SmoothnessMax);
            s.occlusion = occ;
            return s;
        }
        ENDHLSL

        // ================================================================================================ UniversalForward
        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }
            ZWrite On
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex FavelaForwardVertex
            #pragma fragment FavelaForwardFragment

            #pragma shader_feature_local _WALL_ALIGNED

            // URP 17.3.0 lighting keywords (mirrors Universal Render Pipeline/Lit ForwardLit; lightmaps / APV / decals intentionally omitted)
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile _ EVALUATE_SH_MIXED EVALUATE_SH_VERTEX
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BLENDING
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_BOX_PROJECTION
            #pragma multi_compile_fragment _ _REFLECTION_PROBE_ATLAS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile_fragment _ _SCREEN_SPACE_OCCLUSION
            #pragma multi_compile_fragment _ _LIGHT_COOKIES
            #pragma multi_compile _ _LIGHT_LAYERS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/RenderingLayers.hlsl"
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Fog.hlsl"
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                half3  normalWS   : TEXCOORD1;
                half4  fogFactorAndVertexLight : TEXCOORD2;   // x fog, yzw additional vertex lights
                half3  vertexSH   : TEXCOORD3;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings FavelaForwardVertex(Attributes input)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                VertexPositionInputs vp = GetVertexPositionInputs(input.positionOS.xyz);
                VertexNormalInputs vn = GetVertexNormalInputs(input.normalOS);
                o.positionCS = vp.positionCS;
                o.positionWS = vp.positionWS;
                o.normalWS = vn.normalWS;
                half fog = 0;
                #if !defined(_FOG_FRAGMENT)
                    fog = ComputeFogFactor(vp.positionCS.z);
                #endif
                o.fogFactorAndVertexLight = half4(fog, VertexLighting(vp.positionWS, vn.normalWS));
                OUTPUT_SH(o.normalWS, o.vertexSH);
                return o;
            }

            void FavelaForwardFragment(Varyings input
                , out half4 outColor : SV_Target0
            #ifdef _WRITE_RENDERING_LAYERS
                , out uint outRenderingLayers : SV_Target1
            #endif
            )
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);

                FavelaSurface fs = FavelaEvaluateSurface(input.positionWS, input.normalWS, true);

                SurfaceData sd = (SurfaceData)0;
                sd.albedo = fs.albedo;
                sd.metallic = fs.metallic;
                sd.specular = half3(0, 0, 0);
                sd.smoothness = fs.smoothness;
                sd.occlusion = fs.occlusion;
                sd.normalTS = half3(0, 0, 1);
                sd.emission = half3(0, 0, 0);
                sd.alpha = 1;

                InputData id = (InputData)0;
                id.positionWS = input.positionWS;
                id.positionCS = input.positionCS;
                id.normalWS = NormalizeNormalPerPixel(fs.normalWS);
                id.viewDirectionWS = GetWorldSpaceNormalizeViewDir(input.positionWS);
                #if defined(MAIN_LIGHT_CALCULATE_SHADOWS)
                    id.shadowCoord = TransformWorldToShadowCoord(input.positionWS);
                #else
                    id.shadowCoord = float4(0, 0, 0, 0);
                #endif
                id.fogCoord = InitializeInputDataFog(float4(input.positionWS, 1.0), input.fogFactorAndVertexLight.x);
                id.vertexLighting = input.fogFactorAndVertexLight.yzw;
                id.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(input.positionCS);   // SSAO lookup (_SCREEN_SPACE_OCCLUSION)
                id.bakedGI = SampleSHPixel(input.vertexSH, id.normalWS);
                id.shadowMask = half4(1, 1, 1, 1);

                half4 color = UniversalFragmentPBR(id, sd);   // applies CreateAmbientOcclusionFactor (SSAO) + soft shadows + additional lights
                color.rgb = MixFog(color.rgb, id.fogCoord);
                color.a = 1;
                outColor = color;
                #ifdef _WRITE_RENDERING_LAYERS
                    outRenderingLayers = EncodeMeshRenderingLayer();
                #endif
            }
            ENDHLSL
        }

        // ================================================================================================ ShadowCaster
        Pass
        {
            Name "ShadowCaster"
            Tags { "LightMode" = "ShadowCaster" }
            ZWrite On
            ZTest LEqual
            ColorMask 0
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex FavelaShadowVertex
            #pragma fragment FavelaShadowFragment
            #pragma multi_compile_instancing
            #pragma multi_compile_vertex _ _CASTING_PUNCTUAL_LIGHT_SHADOW

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"

            float3 _LightDirection;
            float3 _LightPosition;

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };

            Varyings FavelaShadowVertex(Attributes input)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, o);
                float3 positionWS = TransformObjectToWorld(input.positionOS.xyz);
                float3 normalWS = TransformObjectToWorldNormal(input.normalOS);
                #if _CASTING_PUNCTUAL_LIGHT_SHADOW
                    float3 lightDirectionWS = normalize(_LightPosition - positionWS);
                #else
                    float3 lightDirectionWS = _LightDirection;
                #endif
                float4 positionCS = TransformWorldToHClip(ApplyShadowBias(positionWS, normalWS, lightDirectionWS));
                o.positionCS = ApplyShadowClamping(positionCS);
                return o;
            }

            half4 FavelaShadowFragment(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                return 0;
            }
            ENDHLSL
        }

        // ================================================================================================ DepthOnly
        Pass
        {
            Name "DepthOnly"
            Tags { "LightMode" = "DepthOnly" }
            ZWrite On
            ColorMask R
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 2.0
            #pragma vertex FavelaDepthVertex
            #pragma fragment FavelaDepthFragment
            #pragma multi_compile_instancing

            struct Attributes { float4 positionOS : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings { float4 positionCS : SV_POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID UNITY_VERTEX_OUTPUT_STEREO };

            Varyings FavelaDepthVertex(Attributes input)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                o.positionCS = TransformObjectToHClip(input.positionOS.xyz);
                return o;
            }

            half FavelaDepthFragment(Varyings input) : SV_TARGET
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                return input.positionCS.z;
            }
            ENDHLSL
        }

        // ================================================================================================ DepthNormals (SSAO source)
        Pass
        {
            Name "DepthNormals"
            Tags { "LightMode" = "DepthNormals" }
            ZWrite On
            Cull [_Cull]

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex FavelaDepthNormalsVertex
            #pragma fragment FavelaDepthNormalsFragment
            #pragma shader_feature_local _WALL_ALIGNED
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/RenderingLayers.hlsl"
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes { float4 positionOS : POSITION; float3 normalOS : NORMAL; UNITY_VERTEX_INPUT_INSTANCE_ID };
            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float3 positionWS : TEXCOORD0;
                half3  normalWS   : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
                UNITY_VERTEX_OUTPUT_STEREO
            };

            Varyings FavelaDepthNormalsVertex(Attributes input)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, o);
                UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o);
                VertexPositionInputs vp = GetVertexPositionInputs(input.positionOS.xyz);
                o.positionCS = vp.positionCS;
                o.positionWS = vp.positionWS;
                o.normalWS = TransformObjectToWorldNormal(input.normalOS);
                return o;
            }

            void FavelaDepthNormalsFragment(Varyings input
                , out half4 outNormalWS : SV_Target0
            #ifdef _WRITE_RENDERING_LAYERS
                , out uint outRenderingLayers : SV_Target1
            #endif
            )
            {
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input);
                // same detail normal as ForwardLit (incl. Revision 1 peeled-brick relief), like URP/Lit with _NORMALMAP;
                // the compiler strips the albedo / smoothness work that this pass does not use
                float3 normalWS = FavelaEvaluateSurface(input.positionWS, input.normalWS, false).normalWS;
                #if defined(_GBUFFER_NORMALS_OCT)
                    float2 octNormalWS = PackNormalOctQuadEncode(normalWS);
                    float2 remappedOctNormalWS = saturate(octNormalWS * 0.5 + 0.5);
                    outNormalWS = half4(PackFloat2To888(remappedOctNormalWS), 0.0);
                #else
                    outNormalWS = half4(NormalizeNormalPerPixel(normalWS), 0.0);
                #endif
                #ifdef _WRITE_RENDERING_LAYERS
                    outRenderingLayers = EncodeMeshRenderingLayer();
                #endif
            }
            ENDHLSL
        }
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
