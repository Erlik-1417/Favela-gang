// Favela/TriplanarLitTiles - A-SCENE1-LANE-04. Written by verification/A-SCENE1-LANE-04/scripts/make_shaders.py; the passes, the noise and the rising damp are those of FavelaTriplanarLitBroken.shader.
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

        // Real ground Y under world XZ (R7 terrain / road / stair-platform colliders only, baked by the Stage B2 builder into T_B2_GroundHeightMap).
        float FavelaGroundY(float3 posWS)
        {
            float2 uv = saturate((posWS.xz - _GroundBounds.xy) * _GroundBounds.zw);
            float h01 = SAMPLE_TEXTURE2D_LOD(_GroundHeightMap, sampler_GroundHeightMap, uv, 0).r;
            return lerp(_GroundHeightRange.x, _GroundHeightRange.y, h01);
        }

        // ------------------------------------------------------------------ tiles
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
