using System;
using UnityEngine;

/// <summary>
/// 2026-12-04 언메이커: 타이틀에서 새 이야기(V2) 화를 골라 곧장 들어가는 「장 고르기」.
/// 고른 화의 #Start 로 뛰고, 그 화에 이를 즈음 보통으로 해 온 사람의 수치를 미리 깔아 둔다(기력·검의·은자·빚·정·혈기).
/// 대본이 화 첫머리에서 스스로 정하는 값(7화·17화의 되돌림 등)은 대본이 다시 덮는다.
/// </summary>
public static class MolakV2Chapters
{
    public static readonly string[] Title = { "떡", "이백 동", "청운검법", "그믐까지 이레", "돼지 이빨", "이자", "쉰 번째", "두 번째 동굴", "같이 쓰는 검", "그믐", "콩 세 알",
        "백야", "막내의 막내", "첫눈", "귀면방", "하후연", "쉰한 번째", "세 번째 동굴", "같이 지키는 겨울", "설삼", "귀원", "하산", "낯선 얼굴들" };
    public static int Count { get { return Title.Length; } }

    // 화:          hp  hpmax gae coin debt dday  jinu gwak yeoni seok baek sul hyeol
    static readonly float[,] Preset = {
        /* 0 */ { 10, 10,  0,   0,  0, -1,  0, 0, 0, 0, 0, 0, 0 },
        /* 1 */ { 10, 10,  0,   0,  0, -1,  0, 0, 0, 0, 0, 0, 0 },
        /* 2 */ { 10, 10,  1,   0,  0,  7,  1, 0, 0, 0, 0, 0, 0 },
        /* 3 */ { 10, 10,  6,   4, 30,  7,  1, 0, 1, 1, 0, 0, 0 },
        /* 4 */ { 10, 10,  6,  54, 30,  2,  1, 0, 1, 1, 0, 0, 0 },
        /* 5 */ { 10, 10,  9,  54, 30,  2,  1, 1, 1, 1, 0, 0, 1 },
        /* 6 */ {  1, 10, 11,  54, 40,  2,  2, 1, 2, 1, 0, 0, 1 },
        /* 7 */ { 10, 10, 11,   0, 30,  7,  0, 0, 0, 0, 0, 0, 1 },
        /* 8 */ { 12, 12, 16,  50, 30,  2,  1, 1, 1, 1, 0, 0, 1 },
        /* 9 */ { 14, 14, 26,  50, 30,  0,  2, 2, 2, 1, 0, 0, 1 },
        /*10 */ { 14, 14, 36,  50, 10, -1,  2, 2, 2, 2, 0, 0, 1 },
        /*11 */ { 14, 14, 36,  20, 10, -1,  2, 2, 2, 3, 0, 0, 1 },
        /*12 */ { 14, 14, 38,  20, 10, -1,  2, 2, 2, 3, 2, 0, 1 },
        /*13 */ { 14, 14, 38,  50, 10, -1,  3, 2, 2, 4, 2, 0, 2 },
        /*14 */ { 14, 14, 39,  50, 10, -1,  3, 2, 2, 5, 2, 0, 2 },
        /*15 */ { 14, 14, 40,  50, 10, -1,  4, 2, 2, 5, 2, 0, 2 },
        /*16 */ { 13, 14, 43,  50, 10, -1,  4, 2, 2, 5, 3, 1, 2 },
        /*17 */ { 10, 16, 43,   0, 30,  7,  0, 0, 0, 0, 0, 0, 2 },
        /*18 */ { 16, 16, 49,  20, 10, -1,  1, 1, 1, 1, 0, 0, 2 },
        /*19 */ { 18, 18, 61,  20, 10, -1,  2, 1, 1, 2, 2, 2, 2 },
        /*20 */ { 18, 18, 61,  20,  0, -1,  2, 1, 2, 2, 2, 2, 2 },
        /*21 */ { 18, 18, 61,  20,  0, -1,  2, 1, 2, 2, 2, 2, 2 },
        /*22 */ { 18, 18, 62,  30,  0, -1,  3, 1, 2, 2, 2, 2, 2 },
    };
    static readonly string[] Keys = { "v2_hp", "v2_hpmax", "v2_gae", "v2_coin", "v2_debt", "v2_dday",
        "v2_aff_jinu", "v2_aff_gwak", "v2_aff_yeoni", "v2_aff_seok", "v2_aff_baek", "v2_aff_sul", "v2_hyeol" };

    public static string Script (int ch) { return "V2_" + ch.ToString("00"); }

    /// <summary>고른 화에 맞는 수치를 깐다. 판을 비운 뒤(ResetState 안에서) 대본을 틀기 직전에 부른다.</summary>
    public static void Apply (int ch)
    {
        ch = Mathf.Clamp(ch, 0, Count - 1);
        MolakStats.Set("v2_on", 1f);
        MolakStats.Set("v2_ch", ch);
        for (int i = 0; i < Keys.Length; i++) MolakStats.Set(Keys[i], Preset[ch, i]);
        // 이야기 갈래 표시: 그 화 앞에서 나왔을 법한 것만
        MolakStats.Set("v2_grab", 0f);
        foreach (var k in new[] { "v2_life", "v2_day", "v2_trap", "v2_help", "v2_alarm", "v2_sober", "v2_k_back", "v2_k_count", "v2_k_takjin", "v2_m1", "v2_m2", "v2_m4", "v2_wrist", "v2_ready", "v2_gmcost", "v2_r", "v2_soa_eye", "v2_soa_saved", "v2_soa_promise", "v2_k_wide", "v2_k_sum", "v2_k_wished", "v2_k_gukbap", "v2_k_sochil", "v2_k_cavecheck", "v2_k_tell21", "v2_name", "v2_k_askwhy", "v2_k_jinucare", "v2_k_token", "v2_k_seal", "v2_k_toldseok", "v2_k_baekbundle", "v2_k_med", "v2_k_sochilwarn", "v2_k_grudge", "v2_k_official", "v2_k_seogang", "v2_k_followbaek", "v2_k_heodam", "v2_bracket" }) MolakStats.Set(k, 0f);   // 2026-12-07 나날
        MolakStats.Set("v2_life", ch >= 7 ? 2f : 1f);
        if (ch == 9) { MolakStats.Set("v2_trap", 1f); MolakStats.Set("v2_help", 1f); MolakStats.Set("v2_sober", 1f); MolakStats.Set("v2_k_back", 1f); }   // 장 고르기로 그믐에 바로 가면 대비를 갖춘 판으로
        if (ch >= 9) MolakStats.Set("v2_tellall", 1f);
        if (ch >= 16) MolakStats.Set("v2_sulsorry", 0f);
        MolakStats.Set("v2_oldsword", 0f);
        MolakStats.Set("g_storypick", 1f);
    }

    // ---- 고르는 창 ----
    public static bool Open;
    static GUIStyle sHead, sBtn, sNum;
    static float builtU = -1f;

    static void Styles (float u)
    {
        if (sHead != null && Mathf.Approximately(builtU, u)) return;
        builtU = u;
        var f = MolakGui.Gowun;
        sHead = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(34 * u), alignment = TextAnchor.MiddleLeft };
        if (f != null) sHead.font = MolakTypography.Heading(f);
        sBtn = new GUIStyle(GUI.skin.label) { fontSize = Mathf.RoundToInt(27 * u), alignment = TextAnchor.MiddleLeft, wordWrap = false, clipping = TextClipping.Clip };
        if (f != null) sBtn.font = f;
        sNum = new GUIStyle(sBtn) { fontSize = Mathf.RoundToInt(21 * u), alignment = TextAnchor.MiddleRight };
        MolakGui.Ink(sHead, new Color(0.83f, 0.71f, 0.42f, 1f));
        MolakGui.Ink(sBtn, new Color(0.93f, 0.89f, 0.83f, 1f));
        MolakGui.Ink(sNum, new Color(0.83f, 0.71f, 0.42f, 0.8f));
    }

    static void Box (Rect r, Color c) { var g = GUI.color; GUI.color = c; GUI.DrawTexture(r, MolakGui.Px); GUI.color = g; }

    /// <summary>타이틀 위에 덮는 창. 하나를 누르면 onPick(화 번호).</summary>
    public static void Draw (float u, float w, float h, Action<int> onPick)
    {
        if (!Open) return;
        Styles(u);
        var g0 = GUI.color; GUI.color = Color.white;
        Box(new Rect(0, 0, w, h), new Color(0.03f, 0.025f, 0.02f, 0.82f));

        bool narrow = w < h;
        int cols = narrow ? 2 : 3;
        int rows = (Count + cols - 1) / cols;
        float pw = Mathf.Min(w - 32 * u, (narrow ? 760f : 1180f) * u);
        float rh = 66 * u, gap = 10 * u, head = 96 * u;
        float ph = Mathf.Min(h - 48 * u, head + rows * (rh + gap) + 40 * u);
        var p = new Rect((w - pw) / 2f, (h - ph) / 2f, pw, ph);
        Box(p, new Color(0.08f, 0.055f, 0.045f, 0.97f));
        var gold = new Color(0.83f, 0.71f, 0.42f, 0.7f);
        Box(new Rect(p.x, p.y, p.width, Mathf.Max(1f, 2f * u)), gold);
        Box(new Rect(p.x, p.yMax - Mathf.Max(1f, 2f * u), p.width, Mathf.Max(1f, 2f * u)), gold);
        GUI.Label(new Rect(p.x + 32 * u, p.y + 18 * u, p.width - 140 * u, 60 * u), "장 고르기", sHead);
        var close = new Rect(p.xMax - 120 * u, p.y + 22 * u, 92 * u, 52 * u);
        GUI.Label(close, "닫기", new GUIStyle(sBtn) { alignment = TextAnchor.MiddleCenter });
        if (GUI.Button(close, GUIContent.none, GUIStyle.none)) { Open = false; GUI.color = g0; return; }

        float cw = (p.width - 64 * u - (cols - 1) * gap) / cols;
        float y0 = p.y + head;
        // 묶음마다 끊어 보이게: 0~10 1묶음 「녹슨 칼」, 11~20 2묶음 「눈 위의 발자국」
        for (int i = 0; i < Count; i++)
        {
            int c = i % cols, r = i / cols;
            var b = new Rect(p.x + 32 * u + c * (cw + gap), y0 + r * (rh + gap), cw, rh);
            if (b.yMax > p.yMax - 12 * u) break;
            bool hot = b.Contains(Event.current.mousePosition);
            Box(b, i <= 10 ? new Color(0.16f, 0.10f, 0.08f, hot ? 1f : 0.85f) : new Color(0.12f, 0.11f, 0.12f, hot ? 1f : 0.85f));
            Box(new Rect(b.x, b.y, Mathf.Max(2f, 3f * u), b.height), new Color(0.62f, 0.13f, 0.10f, 0.9f));
            GUI.Label(new Rect(b.x + 18 * u, b.y, 70 * u, b.height), i + "화", sNum);
            GUI.Label(new Rect(b.x + 100 * u, b.y, b.width - 110 * u, b.height), Title[i], sBtn);
            if (GUI.Button(b, GUIContent.none, GUIStyle.none)) { Open = false; MolakSfx.TitleBtn(); GUI.color = g0; onPick(i); return; }
        }
        // 창 바깥을 누르면 닫힌다(창 안의 빈자리는 막아 둔다)
        var e = Event.current;
        if (e.type == EventType.MouseDown) { if (!p.Contains(e.mousePosition)) Open = false; e.Use(); }
        GUI.color = g0;
    }
}
