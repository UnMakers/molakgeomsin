using System.Collections.Generic;
using System.Text;
using System.Text.RegularExpressions;
using UnityEngine;

/// <summary>
/// 2026-12-12 선택지 결과 미리보기(시안 C) + 왼쪽 띠(시안 A).
/// 선택지가 가리키는 라벨 덩어리를 대본에서 읽어, 조건 없이 바뀌는 수치(@set v2_x=v2_x±N)를 작은 표로 만든다.
///  - 몸(v2_hp) · 검의(v2_gae) · 닢(v2_coin) · 빚(v2_debt): 수치까지
///  - 정(v2_aff_*): 「이름 +N」 (2026-12-13 하트에서 바꿈)
///  - 혈기(v2_hyeol): ▲ 만
///  - 덩어리 안에 random( 가 있으면 「운」
/// 덩어리 = 라벨 다음 줄부터 다음 라벨·@stop·조건 없는 @goto 까지.
/// 띠 색은 그 선택의 가장 무거운 결과: 위험(몸이 줄거나 운) 빨강 > 혈기 자주 > 정 분홍 > 돈 금 > 검의 옥 > 없음.
/// 짧은 말대꾸(시안 B): 글귀가 따옴표로 시작하면 Quick — 카드를 얇게, 인장 없이, 그림을 접지 않는다.
/// </summary>
public static class MolakChoiceFx
{
    public const int None = 0, Risk = 1, Curse = 2, Bond = 3, Money = 4, Skill = 5;
    public struct Fx { public string Tags; public int Bar; }

    static readonly Dictionary<string, Fx> cache = new Dictionary<string, Fx>();
    static readonly Regex SetRx = new Regex(@"^@set\s+(v2_[a-z_]+)\s*=\s*\1\s*([+-])\s*(\d+)\s*$");
    static readonly Dictionary<string, string> AffName = new Dictionary<string, string> {
        { "v2_aff_soa", "소아" }, { "v2_aff_jinu", "진우" }, { "v2_aff_gwak", "곽두" }, { "v2_aff_yeoni", "연이" },
        { "v2_aff_seok", "사부" }, { "v2_aff_baek", "백야" }, { "v2_aff_sul", "설" } };

    public static void ClearCache () { cache.Clear(); }

    public static bool Quick (string label)
    {
        if (string.IsNullOrEmpty(label)) return false;
        string t = label.TrimStart();
        return t.Length > 0 && (t[0] == '"' || t[0] == '“') && !t.Contains(" — ");
    }

    public static Color BarColor (int bar, bool night)
    {
        switch (bar)
        {
            case Risk: return new Color(0.85f, 0.25f, 0.20f, 1f);
            case Curse: return new Color(0.52f, 0.22f, 0.50f, 1f);
            case Bond: return new Color(0.80f, 0.36f, 0.52f, 1f);
            case Money: return new Color(0.80f, 0.62f, 0.20f, 1f);
            case Skill: return new Color(0.27f, 0.55f, 0.45f, 1f);
        }
        return night ? new Color(0.42f, 0.40f, 0.37f, 1f) : new Color(0.62f, 0.59f, 0.55f, 1f);
    }

    public static Fx Get (string scriptPath, string gotoPath)
    {
        if (string.IsNullOrEmpty(gotoPath)) return new Fx();
        string key = scriptPath + "|" + gotoPath;
        Fx f;
        if (cache.TryGetValue(key, out f)) return f;
        f = Build(scriptPath, gotoPath);
        cache[key] = f;
        return f;
    }

    static Fx Build (string scriptPath, string gotoPath)
    {
        string script = scriptPath, label = gotoPath;
        int hash = gotoPath.IndexOf('#');
        if (hash > 0) { script = gotoPath.Substring(0, hash); label = gotoPath.Substring(hash + 1); }
        else if (hash == 0) label = gotoPath.Substring(1);
        string src = null;
        try { src = MolakScript.LoadSource(script); } catch { }
        if (src == null) return new Fx();
        var rows = src.Split('\n');
        int start = -1;
        for (int i = 0; i < rows.Length; i++) { var t = rows[i].Trim(); if (t.StartsWith("#") && t.Substring(1).Trim() == label) { start = i + 1; break; } }
        if (start < 0) return new Fx();

        var delta = new Dictionary<string, int>();
        var order = new List<string>();
        bool luck = false;
        for (int i = start; i < rows.Length; i++)
        {
            string t = rows[i].Trim();
            if (t.Length == 0 || t[0] == ';') continue;
            if (t.StartsWith("#")) break;
            if (t.Contains("random(")) luck = true;
            if (t.StartsWith("@stop")) break;
            if (t.StartsWith("@goto") && !t.Contains(" if:")) break;
            if (!t.StartsWith("@set") || t.Contains(" if:")) continue;
            var m = SetRx.Match(t);
            if (!m.Success) continue;
            int n = int.Parse(m.Groups[3].Value) * (m.Groups[2].Value == "-" ? -1 : 1);
            string v = m.Groups[1].Value;
            if (!delta.ContainsKey(v)) { delta[v] = 0; order.Add(v); }
            delta[v] += n;
        }

        var sb = new StringBuilder();
        int bar = None;
        System.Action<string, string> chip = (txt, col) => { if (sb.Length > 0) sb.Append("  "); sb.Append("<color=").Append(col).Append('>').Append(txt).Append("</color>"); };
        foreach (var v in order)
        {
            int d = delta[v]; if (d == 0) continue;
            string sg = d > 0 ? "+" : "−"; int a = Mathf.Abs(d);
            if (v == "v2_hp") { chip("몸 " + sg + a, d < 0 ? "#E2574C" : "#6FC7A2"); if (d < 0) bar = Risk; }
            else if (v == "v2_hpmax") chip("기력 " + sg + a, "#6FC7A2");
            else if (v == "v2_gae") { chip("검의 " + sg + a, "#6FC7A2"); if (bar == None) bar = Skill; }
            else if (v == "v2_coin") { chip("닢 " + sg + a, "#E0B04A"); if (bar == None || bar == Skill) bar = Money; }
            else if (v == "v2_debt") { chip("빚 " + sg + a + "냥", d > 0 ? "#E2574C" : "#E0B04A"); if (bar == None || bar == Skill) bar = Money; }
            else if (v == "v2_name") { chip("명성 " + sg + a, "#E0B04A"); if (bar == None) bar = Skill; }   // 2026-12-12 3묶음
            else if (v == "v2_hyeol") { chip(d > 0 ? "혈기 ▲" : "혈기 ▼", "#B98AD0"); if (d > 0 && bar != Risk) bar = Curse; }
            else if (AffName.ContainsKey(v)) { chip(AffName[v] + " " + sg + a, "#E07BA3"); if (bar == None || bar == Skill || bar == Money) bar = Bond; }   // 2026-12-13 언메이커: 하트 말고 「이름 +1」
        }
        if (luck) { chip("운", "#B5AA9C"); if (bar != Curse) bar = Risk; }
        return new Fx { Tags = sb.ToString(), Bar = bar };
    }
}
