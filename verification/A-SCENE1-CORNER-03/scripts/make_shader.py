"""FavelaTriplanarLitBroken.shader = FavelaTriplanarLit.shader (read only) with the photo plaster, the sharp broken edges and the grey cement layer. Every replacement must match exactly once, so passes, keywords and weathering stay those of the original."""
import os,sys
S=os.path.dirname(os.path.abspath(__file__))+"/../../../unity/FavelaURPTest/Assets/Favela/Shaders/"; t=open(S+"FavelaTriplanarLit.shader",encoding="utf8").read()
def rep(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a[:80]); t=t.replace(a,b)
def cut(a,b,new):                                                # replaces everything from a up to and including b
    global t
    i=t.index(a); j=t.index(b,i)+len(b); assert t.count(a)==1,a[:80]; t=t[:i]+new+t[j:]
rep("// Favela/TriplanarLit — A-STAGEB-MAT-01 (Stage B2).","""// Favela/TriplanarLitBroken — A-SCENE1-CORNER-02, made cheaper in A-SCENE1-CORNER-03. Written by verification/A-SCENE1-CORNER-03/scripts/make_shader.py from FavelaTriplanarLit.shader; same passes, same weathering. What is different:
//   - photo plaster: _BaseMap and _BumpMap are the photo, _RoughMap its roughness (smoothness = (1 - rough) x _Smoothness). No mask map, no metal.
//   - fallen plaster: same noise field, scale and thresholds as in the original, so the patches keep their places. The outline is broken into angular chips: the field is read at
//     the nearest point of two jittered grids (_PeelChips metres, x and y), so every small cell breaks off as a whole.
//   - the jitter of the grids and the fine noise come from two small tiling textures that every house shares: T_S1_BreakCells (one random point per cell; the finest grain in
//     blue) and T_S1_BreakNoise (one period = 1 / _BreakMaps.x metres). build_scene1_corner_r1.py writes them and starts the cracks with the same formula; change both together.
//   - three layers: paint, a ring of rough grey cement (the photo again, _CementTileScale, _PeelMortarColor), brick. _PeelDepth (metres): paint to cement, cement to brick. The
//     steps show as bent normals and as contact shade under the edge, not as geometry.
//   - colour band: _PeelBand = (height of the band's top, threshold below it, fade length, 0). Wall and band materials of one house carry the same values, so a patch runs over the line.
//   - cost: chip work happens only within reach of an edge. The slope of the slow field comes from the screen derivatives, the points of the grids are read once per pixel, and the
//     neighbour samples for relief and contact shade stop where they fade out. The DepthNormals pass keeps the relief, because the ambient occlusion draws the dark line along an edge from it, with one sample instead of four for the picture.
//   - chips and fine noise fade out when a pixel gets larger than they are, so nothing sparkles far away.
// The text below is the original's.
// Favela/TriplanarLit — A-STAGEB-MAT-01 (Stage B2).""")
rep('Shader "Favela/TriplanarLit"','Shader "Favela/TriplanarLitBroken"')
rep('[NoScaleOffset] _MaskMap ("Mask (R metal, G AO, A smooth)", 2D) = "white" {}','[NoScaleOffset] _RoughMap ("Roughness (R, linear)", 2D) = "white" {}')
rep('        _Metallic ("Metallic (x Mask.R)", Range(0, 1)) = 0\n',''); rep('_Smoothness ("Smoothness (x Mask.A)", Range(0, 1)) = 0.5','_Smoothness ("Smoothness (x (1 - Roughness))", Range(0, 1)) = 1')
rep('        _OcclusionStrength ("Occlusion Strength (Mask.G)", Range(0, 1)) = 1\n','')
rep('        _PeelMortarWidth ("Mortar Halo Width (FBM units)", Range(0, 0.1)) = 0.03\n','''        _PeelBand ("Colour band (top Y, threshold below, fade m, -)", Vector) = (-1000, 0.75, 0.22, 0)
        _PeelChips ("Chip sizes (m, m)", Vector) = (0.045, 0.016, 0, 0)
        _PeelDepth ("Depth paint-cement, cement-brick (m)", Vector) = (0.004, 0.009, 0, 0)
''')
rep('_PeelMortarColor ("Mortar Color", Color) = (0.70, 0.69, 0.66, 1)','_PeelMortarColor ("Cement Color / photo average", Color) = (0.90, 0.93, 0.94, 1)\n        _CementTileScale ("Cement tiles per meter", Float) = 1.1\n        [NoScaleOffset] _BreakNoise ("Fine noise of the edge (R, linear, tiling)", 2D) = "gray" {}\n        [NoScaleOffset] _BreakCells ("Points of the chip grids (RG), grain (B), linear, no mips", 2D) = "gray" {}\n        _BreakMaps ("Fine noise periods per meter (outline, grain), cells, pixels of the noise", Vector) = (0.1736111, 2.7777778, 512, 1536)')
rep('            half _Metallic;\n',''); rep('            half _OcclusionStrength;\n',''); rep('            float _PeelMortarWidth;\n','            float4 _PeelBand;\n            float4 _PeelChips;\n            float4 _PeelDepth;\n            float _CementTileScale;\n            float4 _BreakMaps;\n')
rep('TEXTURE2D(_MaskMap);  SAMPLER(sampler_MaskMap);','TEXTURE2D(_RoughMap); SAMPLER(sampler_RoughMap);\n        TEXTURE2D(_BreakNoise); SAMPLER(sampler_BreakNoise);   // repeat, trilinear\n        TEXTURE2D(_BreakCells);                               // points with sampler_PointRepeat, grain with sampler_LinearRepeat')
rep('        struct FavelaSurface {','''        // ------------------------------------------------------------------ broken plaster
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

        struct FavelaSurface {''')
rep('half4 mask = FavelaSample(TEXTURE2D_ARGS(_MaskMap, sampler_MaskMap), p);','half rough = FavelaSample(TEXTURE2D_ARGS(_RoughMap, sampler_RoughMap), p).r;')
rep('half smooth = mask.a * _Smoothness;','half smooth = (1.0h - rough) * _Smoothness;'); rep('half occ = lerp(1.0h, mask.g, _OcclusionStrength);','half occ = 1.0h;'); rep('mask.r * _Metallic','0.0h')
cut('            // Revision 1: localized peeling plaster','            #endif\n','''            // fallen plaster: paint, grey cement, brick (wall-aligned plaster only)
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
''')
rep('float pixelWS = length(fwidth(posWS));','float3 ddxP = ddx(posWS), ddyP = ddy(posWS);\n            float pixelWS = length(fwidth(posWS));')
# the depth-normals pass needs no colour: one mask sample is enough there
rep('FavelaEvaluateSurface(float3 posWS, half3 vertexNormalWS)','FavelaEvaluateSurface(float3 posWS, half3 vertexNormalWS, bool picture)'); rep('FavelaEvaluateSurface(input.positionWS, input.normalWS);','FavelaEvaluateSurface(input.positionWS, input.normalWS, true);'); rep('FavelaEvaluateSurface(input.positionWS, input.normalWS).normalWS','FavelaEvaluateSurface(input.positionWS, input.normalWS, false).normalWS')
assert '_MaskMap' not in t.split('Shader "Favela')[1]
open(S+"FavelaTriplanarLitBroken.shader","w",encoding="utf8",newline="\n").write(t); print("written",len(t))
