"""Variants of a plaster shader with one part switched off each, to measure what the parts cost: s2_* for the second delivery's shader, s3_* for the present one. usage: python shader_parts.py FILE.shader OUT_DIR"""
import os,sys
src=open(sys.argv[1],encoding="utf8").read(); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
def make(name,*reps):
    t=src.replace('Shader "Favela/TriplanarLitBroken"',f'Shader "Hidden/S1/{name}"',1)
    for a,b in reps:
        assert t.count(a)>=1,(name,a[:70]); t=t.replace(a,b)
    open(f"{out}/{name}.shader","w",encoding="utf8",newline="\n").write(t)
if "_BreakNoise" in src:
    near="if (abs(b.f0 - cutAt) < reach)"
    make("s3_a_no_edge_depthnormals",(near,"if (picture && abs(b.f0 - cutAt) < reach)"))
    make("s3_b_no_edge_at_all",("if (b.f0 < cutAt + reach)      // perhaps","if (false)      // perhaps"),("if (b.f0 > cutAt - reach)","if (b.f0 > cutAt)"))
    make("s3_c_no_neighbour_taps",("if (near > 0.0)","if (false)"))
    make("s3_d_one_centre_tap",("if (!picture) C =","if (true) C ="))
    make("s3_e_no_chips",("if (b.n1 > 0.0) c1","if (false) c1"),("if (b.n2 > 0.0) c2","if (false) c2"),("if (b.n1 > 0.0) FavelaChip","if (false) FavelaChip"),("if (b.n2 > 0.0) FavelaChip","if (false) FavelaChip"))
    make("s3_f_no_fine_noise",("FavelaBreakNoise(w * _BreakMaps.x, b.lod) * 0.035 * b.k","0.0"),("(SAMPLE_TEXTURE2D_LOD(_BreakCells, sampler_LinearRepeat, w * _BreakMaps.y, 0).b - 0.5) * 0.012 * b.n2","0.0"))
else:
    near="if (b.f0 < cutAt + reach)      // close to an edge"
    taps="float2 L = FavelaLayers(b, w - float2(e, 0)), R = FavelaLayers(b, w + float2(e, 0)), D = FavelaLayers(b, w - float2(0, e)), U = FavelaLayers(b, w + float2(0, e)), U2 = FavelaLayers(b, w + float2(0, 2.4 * e));"
    four="if (!picture) C = FavelaLayers(b, w);"
    make("s2_full")
    make("s2_a_no_edge_depthnormals",(near,near.replace("if (","if (picture && ")),("if (b.f0 > cutAt - reach)","if (b.f0 > cutAt - (picture ? reach : 0))"))
    make("s2_b_no_edge_at_all",(near,"if (false)"),("if (b.f0 > cutAt - reach)","if (b.f0 > cutAt)"))
    make("s2_c_no_neighbour_taps",(taps,"float2 L = 0, R = 0, D = 0, U = 0, U2 = 0;"))
    make("s2_d_one_centre_tap",(four,"if (true) C = FavelaLayers(b, w);"))
    make("s2_e_no_chips",("if (n1 > 0.0) c1","if (false) c1"),("if (n2 > 0.0) c2","if (false) c2"))
    make("s2_f_no_fine_noise",("(FavelaFbm3(float3(w * 9.0, 5.0)) - 0.5) * 0.035 * b.k","0.0"),("(FavelaFbm3(float3(w * 40.0, 9.0)) - 0.5) * 0.012 * n2","0.0"))
    make("s2_g_no_gradient_probe",("b.grad = float2(FavelaPeelField(posWS + p.tangentSide * h) - b.f0, FavelaPeelField(posWS + float3(0, h, 0)) - b.f0) / h;","b.grad = float2(0.3, 0.3);"))
print(len(os.listdir(out)),"variants")
