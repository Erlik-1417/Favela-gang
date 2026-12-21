// Favela/TerrainSplatLit — A-STAGEB-TERRAIN-01 (Stage B3). URP 17.3.0 (Unity 6000.3) continuous ground splat for the UV-less
// TERRAIN_District_Zones mesh. Architecture follows Favela/TriplanarLit (Stage B2): same lighting path, same 4 passes, SRP Batcher safe.
//
// Why: R7 assigns road / sidewalk / path / largo / dirt per 0.15 m grid face, so every material boundary is a stair-step. This shader renders
// the 5 ground slots with ONE material whose layer weights come from T_B3_TerrainSplatMap (1024^2, 5.86 cm texels) baked from the exact
// analytical Stage A v3 street field (verification/A-STAGEB-TERRAIN-01/scripts/gen_splat.py). The mesh and its collider are untouched.
//
// Splat channels (linear RGBA8, sampled bilinear / clamp by world XZ; Blender plan (x, y) = Unity (-x, -z)):
//   R road   distance code 0.5 - d / span of the Rua Principal carriageway (0.5 = asphalt edge)  -> smoothstep around 0.5 = sub-texel curve
//   G paved  distance code of every paved surface (sidewalk, path / alley, largo, road)            -> + world noise: hand-poured, worn edge
//   B grass  humid tropical grass / moss weight on bare non-walkable soil
//   A wear   curb / gutter moisture (on asphalt) and concrete-to-soil dust (elsewhere)
// Layers (planar world XZ projection in METERS x tiles/m, analytic gradients -> no seams): asphalt (T_B2_Asphalt_*), concrete
//   (T_ConcreteGround_*), soil (T_DirtGround_*), grass (T_B3_GrassGround_BaseColor over the soil normal / mask). Mask map layout as Stage B2:
//   R metallic, G occlusion, A smoothness.
// Passes: UniversalForward (main + additional lights, soft shadows, SSAO via _SCREEN_SPACE_OCCLUSION + UniversalFragmentPBR, SH ambient, fog,
//   light layers / cookies / Forward+), ShadowCaster, DepthOnly, DepthNormals (SSAO Source = DepthNormals). SRP Batcher compatible.
Shader "Favela/TerrainSplatLit"
{
    Properties
    {
        [NoScaleOffset] _SplatMap ("Splat Map (R road, G paved, B grass, A wear; linear)", 2D) = "black" {}
        _SplatTransform ("Splat UV = posWS.xz * xy + zw", Vector) = (-0.0166667, -0.0166667, 0, 0)
        _SplatCodeSpan ("Distance code span (m)", Float) = 1

        [Header(Asphalt)]
        [NoScaleOffset] _AsphaltMap ("Asphalt Base (sRGB)", 2D) = "white" {}
        [Normal][NoScaleOffset] _AsphaltNormal ("Asphalt Normal", 2D) = "bump" {}
        [NoScaleOffset] _AsphaltMask ("Asphalt Mask", 2D) = "white" {}
        _AsphaltTint ("Asphalt Tint", Color) = (1, 1, 1, 1)
        _AsphaltTile ("Asphalt tiles / m", Float) = 0.33333
        _AsphaltSmoothness ("Asphalt Smoothness (x Mask.A)", Range(0, 1)) = 1
        _AsphaltBump ("Asphalt Normal Strength", Range(0, 2)) = 1

        [Header(Concrete paving)]
        [NoScaleOffset] _ConcreteMap ("Concrete Base (sRGB)", 2D) = "white" {}
        [Normal][NoScaleOffset] _ConcreteNormal ("Concrete Normal", 2D) = "bump" {}
        [NoScaleOffset] _ConcreteMask ("Concrete Mask", 2D) = "white" {}
        _ConcreteTint ("Concrete Tint", Color) = (1, 1, 1, 1)
        _ConcreteTile ("Concrete tiles / m", Float) = 0.33333
        _ConcreteSmoothness ("Concrete Smoothness (x Mask.A)", Range(0, 1)) = 1
        _ConcreteBump ("Concrete Normal Strength", Range(0, 2)) = 1

        [Header(Soil)]
        [NoScaleOffset] _DirtMap ("Soil Base (sRGB)", 2D) = "white" {}
        [Normal][NoScaleOffset] _DirtNormal ("Soil Normal", 2D) = "bump" {}
        [NoScaleOffset] _DirtMask ("Soil Mask", 2D) = "white" {}
        _DirtTint ("Soil Tint", Color) = (1, 1, 1, 1)
        _DirtTile ("Soil tiles / m", Float) = 0.5
        _DirtSmoothness ("Soil Smoothness (x Mask.A)", Range(0, 1)) = 1
        _DirtBump ("Soil Normal Strength", Range(0, 2)) = 1

        [Header(Tropical grass and moss)]
        [NoScaleOffset] _GrassMap ("Grass Base (sRGB)", 2D) = "white" {}
        _GrassTint ("Grass Tint", Color) = (1, 1, 1, 1)
        _GrassTile ("Grass tiles / m", Float) = 0.6
        _GrassSmoothness ("Grass Smoothness", Range(0, 1)) = 0.12
        _GrassBreakup ("Grass Breakup (patchiness)", Range(0, 1)) = 0.55
        _GrassDryColor ("Dry Grass Tint", Color) = (0.62, 0.56, 0.40, 1)
        _GrassDryAmount ("Dry Grass Amount", Range(0, 1)) = 0.25

        [Header(Edges)]
        _EdgeNoiseAmp ("Paved edge noise (m)", Range(0, 0.3)) = 0.09
        _EdgeNoiseScale ("Paved edge noise frequency (1/m)", Range(0.5, 12)) = 3.2
        _RoadEdgeNoiseAmp ("Asphalt edge noise (m)", Range(0, 0.15)) = 0.025
        _EdgeSoftness ("Edge softness (m)", Range(0.001, 0.2)) = 0.018
        _SoilCrumb ("Soil crumbs on paving edge (m)", Range(0, 0.4)) = 0.16
        _GutterDarken ("Gutter / curb moisture darkening", Range(0, 1)) = 0.32
        _DustAmount ("Concrete-to-soil dust", Range(0, 1)) = 0.45
        _DustColor ("Dust Color", Color) = (0.72, 0.64, 0.52, 1)

        [Header(Macro Variation)]
        _MacroVariationStrength ("Macro Tone Variation", Range(0, 0.4)) = 0.08
        _MacroScale ("Macro Frequency (1/m)", Range(0.01, 2)) = 0.16
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "UniversalMaterialType" = "Lit" "IgnoreProjector" = "True" "Queue" = "Geometry" }
        LOD 300

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.core/ShaderLibrary/Common.hlsl"
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        CBUFFER_START(UnityPerMaterial)
            float4 _SplatTransform;
            float _SplatCodeSpan;
            half4 _AsphaltTint; float _AsphaltTile; half _AsphaltSmoothness; half _AsphaltBump;
            half4 _ConcreteTint; float _ConcreteTile; half _ConcreteSmoothness; half _ConcreteBump;
            half4 _DirtTint; float _DirtTile; half _DirtSmoothness; half _DirtBump;
            half4 _GrassTint; float _GrassTile; half _GrassSmoothness; half _GrassBreakup; half4 _GrassDryColor; half _GrassDryAmount;
            float _EdgeNoiseAmp; float _EdgeNoiseScale; float _RoadEdgeNoiseAmp; float _EdgeSoftness; float _SoilCrumb;
            half _GutterDarken; half _DustAmount; half4 _DustColor;
            half _MacroVariationStrength; float _MacroScale;
        CBUFFER_END

        TEXTURE2D(_SplatMap);       SAMPLER(sampler_SplatMap);       // bilinear, clamp
        TEXTURE2D(_AsphaltMap);     SAMPLER(sampler_AsphaltMap);     // repeat, trilinear, aniso: albedo / mask / grass
        TEXTURE2D(_AsphaltNormal);  SAMPLER(sampler_AsphaltNormal);  // repeat, trilinear, aniso: normals (kept live in DepthNormals when albedo is stripped)
        TEXTURE2D(_AsphaltMask);
        TEXTURE2D(_ConcreteMap);    TEXTURE2D(_ConcreteNormal);  TEXTURE2D(_ConcreteMask);
        TEXTURE2D(_DirtMap);        TEXTURE2D(_DirtNormal);      TEXTURE2D(_DirtMask);
        TEXTURE2D(_GrassMap);

        // ------------------------------------------------------------------ procedural noise (same hash as Favela/TriplanarLit)
        float FavelaHash12(float2 p)
        {
            float3 p3 = frac(float3(p.xyx) * 0.1031);
            p3 += dot(p3, p3.yzx + 33.33);
            return frac((p3.x + p3.y) * p3.z);
        }
        float FavelaNoise2(float2 x)
        {
            float2 i = floor(x), f = frac(x);
            f = f * f * (3.0 - 2.0 * f);
            float a = FavelaHash12(i), b = FavelaHash12(i + float2(1, 0)), c = FavelaHash12(i + float2(0, 1)), d = FavelaHash12(i + float2(1, 1));
            return lerp(lerp(a, b, f.x), lerp(c, d, f.x), f.y);
        }
        float FavelaFbm2(float2 x)
        {
            return (0.5 * FavelaNoise2(x) + 0.25 * FavelaNoise2(x * 2.03 + 5.1) + 0.125 * FavelaNoise2(x * 4.01 + 11.7)) / 0.875;
        }

        struct FavelaLayer { half3 albedo; half3 nTS; half metallic; half smoothness; half occlusion; };

        FavelaLayer FavelaSampleLayer(TEXTURE2D_PARAM(baseMap, s), TEXTURE2D_PARAM(nrmMap, s2), TEXTURE2D_PARAM(maskMap, s3),
                                       float2 posXZ, float2 dx, float2 dy, float tile, half4 tint, half smooth, half bump)
        {
            FavelaLayer l;
            float2 uv = posXZ * tile;
            l.albedo = SAMPLE_TEXTURE2D_GRAD(baseMap, s, uv, dx * tile, dy * tile).rgb * tint.rgb;
            l.nTS = UnpackNormalScale(SAMPLE_TEXTURE2D_GRAD(nrmMap, s2, uv, dx * tile, dy * tile), bump);
            half4 m = SAMPLE_TEXTURE2D_GRAD(maskMap, s3, uv, dx * tile, dy * tile);
            l.metallic = 0; l.occlusion = m.g; l.smoothness = m.a * smooth;
            return l;
        }

        struct FavelaSurface { half3 albedo; half3 normalWS; half metallic; half smoothness; half occlusion; };

        // Evaluates the four layers and blends them with the continuous splat. posWS / normalWS in world space.
        FavelaSurface FavelaEvaluateSplat(float3 posWS, half3 normalWS)
        {
            float2 xz = posWS.xz;
            float2 dx = ddx(xz), dy = ddy(xz);

            // ---- splat (distance codes) -> layer weights with sub-texel smooth edges
            float2 suv = xz * _SplatTransform.xy + _SplatTransform.zw;
            half4 sp = SAMPLE_TEXTURE2D(_SplatMap, sampler_SplatMap, suv);
            float span = max(_SplatCodeSpan, 1e-3);
            float dPaved = (0.5 - sp.g) * span;                // signed distance (m) to the paved edge, < 0 on paving
            float dRoad = (0.5 - sp.r) * span;                 // signed distance (m) to the asphalt edge, < 0 on asphalt
            float nEdge = FavelaFbm2(xz * _EdgeNoiseScale) - 0.5;
            float nFine = FavelaNoise2(xz * _EdgeNoiseScale * 4.7 + 17.3) - 0.5;
            float aa = max(length(float2(fwidth(dPaved), 0)) * 0.75, _EdgeSoftness);
            float aaR = max(length(float2(fwidth(dRoad), 0)) * 0.75, _EdgeSoftness * 0.6);
            half paved = 1.0h - smoothstep(-aa, aa, dPaved + (nEdge * 1.0 + nFine * 0.35) * _EdgeNoiseAmp * 2.0);
            half road = 1.0h - smoothstep(-aaR, aaR, dRoad + nFine * _RoadEdgeNoiseAmp * 2.0);
            road *= paved;
            half concrete = paved - road;
            half soil = 1.0h - paved;
            // grass: soft splat weight sharpened by world-space clumps (organic, never a smooth airbrushed gradient)
            float clump = FavelaFbm2(xz * 1.7 + 3.1);
            half grass = saturate((sp.b - (clump - 0.5) * _GrassBreakup - 0.18) * 2.4) * soil;
            soil -= grass;

            // ---- layers
            FavelaLayer la = FavelaSampleLayer(TEXTURE2D_ARGS(_AsphaltMap, sampler_AsphaltMap), TEXTURE2D_ARGS(_AsphaltNormal, sampler_AsphaltNormal), TEXTURE2D_ARGS(_AsphaltMask, sampler_AsphaltMap),
                                               xz, dx, dy, _AsphaltTile, _AsphaltTint, _AsphaltSmoothness, _AsphaltBump);
            FavelaLayer lc = FavelaSampleLayer(TEXTURE2D_ARGS(_ConcreteMap, sampler_AsphaltMap), TEXTURE2D_ARGS(_ConcreteNormal, sampler_AsphaltNormal), TEXTURE2D_ARGS(_ConcreteMask, sampler_AsphaltMap),
                                               xz, dx, dy, _ConcreteTile, _ConcreteTint, _ConcreteSmoothness, _ConcreteBump);
            FavelaLayer ld = FavelaSampleLayer(TEXTURE2D_ARGS(_DirtMap, sampler_AsphaltMap), TEXTURE2D_ARGS(_DirtNormal, sampler_AsphaltNormal), TEXTURE2D_ARGS(_DirtMask, sampler_AsphaltMap),
                                               xz, dx, dy, _DirtTile, _DirtTint, _DirtSmoothness, _DirtBump);
            float2 guv = xz * _GrassTile;
            half3 grassAlb = SAMPLE_TEXTURE2D_GRAD(_GrassMap, sampler_AsphaltMap, guv, dx * _GrassTile, dy * _GrassTile).rgb * _GrassTint.rgb;
            half dry = saturate((FavelaFbm2(xz * 0.35 + 41.0) - 0.55) * 3.0) * _GrassDryAmount;
            grassAlb = lerp(grassAlb, grassAlb * _GrassDryColor.rgb * 1.6h, dry);

            // soil crumbs / dust creeping onto the paving near its edge (thin, broken band; not a sterile vector stripe)
            half crumb = saturate(1.0h - (-dPaved) / max(_SoilCrumb, 1e-3)) * saturate((FavelaNoise2(xz * 9.0 + 7.7) - 0.35) * 2.2) * concrete;
            half3 concAlb = lerp(lc.albedo, ld.albedo * 1.05h, crumb * 0.65h);

            half3 albedo = la.albedo * road + concAlb * concrete + ld.albedo * soil + grassAlb * grass;
            half3 nTS = la.nTS * road + lc.nTS * concrete + ld.nTS * (soil + grass * 0.6h) + half3(0, 0, 1) * grass * 0.4h;
            half smooth = la.smoothness * road + lc.smoothness * concrete + ld.smoothness * soil + _GrassSmoothness * grass;
            half occ = la.occlusion * road + lc.occlusion * concrete + ld.occlusion * (soil + grass);

            // ---- edge wear: gutter moisture on the asphalt, dust on concrete / soil near the paved edge
            half wear = sp.a;
            half gutter = wear * road;
            albedo *= 1.0h - gutter * _GutterDarken;
            smooth = lerp(smooth, saturate(smooth + 0.10h), gutter * 0.6h);   // damp gutter: a touch smoother
            half dust = wear * (1.0h - road) * _DustAmount * (1.0h - grass);
            albedo = lerp(albedo, albedo * _DustColor.rgb * 1.35h, dust);
            smooth *= 1.0h - dust * 0.5h;

            // ---- macro tone variation (breaks texture repetition at distance)
            half macro = (FavelaFbm2(xz * _MacroScale + 13.0) - 0.5) * 2.0;
            albedo *= 1.0h + macro * _MacroVariationStrength;

            // ---- normal: planar XZ tangent frame (T = +X, B = +Z) reoriented onto the geometric normal (whiteout-style)
            half3 n = normalize(normalWS);
            half3 detail = half3(nTS.x, 0, nTS.y);
            FavelaSurface s;
            s.normalWS = normalize(n + detail * saturate(n.y * 1.25h));
            s.albedo = saturate(albedo);
            s.metallic = 0;
            s.smoothness = saturate(smooth);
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
            Cull Back

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex FavelaForwardVertex
            #pragma fragment FavelaForwardFragment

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

                FavelaSurface fs = FavelaEvaluateSplat(input.positionWS, input.normalWS);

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
            Cull Back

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
            Cull Back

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
            Cull Back

            HLSLPROGRAM
            #pragma target 3.5
            #pragma vertex FavelaDepthNormalsVertex
            #pragma fragment FavelaDepthNormalsFragment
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
                // same detail normal as ForwardLit (like URP/Lit with _NORMALMAP); the compiler strips the unused albedo work
                float3 normalWS = FavelaEvaluateSplat(input.positionWS, input.normalWS).normalWS;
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
