using UnityEngine;

/// <summary>0.5.9 글씨 효과와 화면 흔들림 설정, 그리고 @vfx 가 다음 문단에 넘기는 효과.
/// 대본에서 낱말에 직접 걸 때: &lt;link=shake&gt;쾅&lt;/link&gt; · tremble(떨림) · wave(물결) · pop(튀어나옴).
/// @vfx kind:hit/heavy/clash/crowd → 다음 문단이 흔들리며 나온다, curse → 다음 문단이 계속 떨린다, rewind → 물결.
/// 따옴표 대사에 「!」가 있으면 글자가 톡 튀어나온다.</summary>
public static class MolakTextFx
{
    public const byte None = 0, Shake = 1, Tremble = 2, Wave = 3, Pop = 4;

    /// <summary>글씨 효과(흔들림·떨림·물결·튀어나옴). 설정에서 끌 수 있다.</summary>
    public static bool TextOn { get { return PlayerPrefs.GetInt("molak_textfx", 1) == 1; } set { PlayerPrefs.SetInt("molak_textfx", value ? 1 : 0); } }
    /// <summary>화면 흔들림. 끄면 MolakVfx.Shake 가 아무것도 하지 않는다.</summary>
    public static bool ShakeOn { get { return PlayerPrefs.GetInt("molak_screenshake", 1) == 1; } set { PlayerPrefs.SetInt("molak_screenshake", value ? 1 : 0); } }

    /// <summary>점검용: 붙은 효과 구간 수, 글자를 옮긴 프레임 수, 마지막 구간 기록.</summary>
    public static int SpansAdded, FramesMoved; public static string LastSpan = "";

    static byte pending; static float pendingAmp, pendingUntil;

    /// <summary>@vfx 종류에 맞춰 다음에 찍히는 문단의 효과를 걸어 둔다(4초 안에 찍히지 않으면 버린다).</summary>
    public static void Arm (string vfxKind)
    {
        byte k = None; float a = 0f;
        switch (vfxKind)
        {
            case "heavy": k = Shake; a = 1f; break;
            case "hit": k = Shake; a = 0.85f; break;
            case "clash": k = Shake; a = 0.6f; break;
            case "shake": k = Shake; a = 0.8f; break;
            case "crowd": k = Shake; a = 0.35f; break;
            case "curse": k = Tremble; a = 1f; break;
            case "rewind": k = Wave; a = 1f; break;
        }
        if (k == None) return;
        pending = k; pendingAmp = a; pendingUntil = Time.realtimeSinceStartup + 4f;
    }

    public static bool TakePending (out byte kind, out float amp)
    {
        kind = pending; amp = pendingAmp;
        bool ok = pending != None && Time.realtimeSinceStartup <= pendingUntil;
        pending = None;
        return ok;
    }

    public static byte FromLink (string id)
    {
        switch ((id ?? "").Trim('"', '\'').ToLowerInvariant())
        {
            case "shake": return Shake;
            case "tremble": return Tremble;
            case "wave": return Wave;
            case "pop": return Pop;
        }
        return None;
    }

    // ── 글자 한 자의 움직임(캔버스 단위). age = 이 글자가 나온 뒤 흐른 시간, i = 글자 번호
    static float Noise (int i, float t, int axis)
    {   // 계단식 난수(-1~1): t 가 1 늘 때마다 새 값 — 펄린보다 흔들림이 또렷하다
        float h = Mathf.Sin(i * 12.9898f + Mathf.Floor(t) * 78.233f + axis * 37.719f) * 43758.5453f;
        return (h - Mathf.Floor(h)) * 2f - 1f;
    }

    /// <summary>오프셋과 배율. 끝난 효과는 false.</summary>
    public static bool Eval (byte kind, float amp, int i, float age, float now, out Vector2 off, out float scale)
    {
        off = Vector2.zero; scale = 1f;
        switch (kind)
        {
            case Shake:
            {
                const float dur = 0.7f;
                if (age < 0f || age > dur) return age < 0f;
                float k = 1f - age / dur; k *= k;
                float A = 12f * amp * k;
                off = new Vector2(Noise(i, now * 30f, 0), Noise(i, now * 30f, 1)) * A;
                return true;
            }
            case Tremble:
            {
                float fadeIn = Mathf.Clamp01(age / 0.25f);
                float A = 2.4f * amp * fadeIn;
                off = new Vector2(Noise(i, now * 16f, 0), Noise(i, now * 16f, 1)) * A;
                return true;
            }
            case Wave:
            {
                float fadeIn = Mathf.Clamp01(age / 0.4f);
                off = new Vector2(0f, Mathf.Sin(now * 3.6f - i * 0.45f) * 3.2f * amp * fadeIn);
                return true;
            }
            case Pop:
            {
                const float dur = 0.24f;
                if (age < 0f || age > dur) return age < 0f;
                float k = age / dur;
                scale = 1f + 0.55f * amp * (1f - k) * (1f - k);
                off = new Vector2(0f, 4f * amp * (1f - k));
                return true;
            }
        }
        return false;
    }
}
