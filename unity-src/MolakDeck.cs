using System.Collections.Generic;
using MolakVn;
using UnityEngine;

/// <summary>
/// 2026-12-13 사건 카드 덱(서울2033식 시험판). 화 순서 대신 날마다 카드 몇 장이 무작위로 뜬다.
/// 카드 목록은 대본 파일 안의 주석 줄로 적는다(대본 하나가 곧 덱):
///   ; @card 이름|무게|조건식|라벨(메모)   — 조건식엔 || 를 써도 된다(메모는 맨 끝 | 뒤)
///     무게 = 뜰 확률 비중(정수·소수). 조건식 = MolakExpr 식(비우면 늘). 라벨은 읽는 사람용.
/// @deck draw:3          — 조건이 맞는 카드 중에서 무게대로 3장을 겹치지 않게 뽑는다. 뽑힌 카드는 v2_dk_이름=1, 나머지는 0.
/// @deck play:이름        — 그 카드를 겪었다고 적는다: v2_dp_이름 +1(겪은 횟수), v2_dd_이름 = v2_day(겪은 날).
/// 대본에서는 @choice "…" goto:#C_이름 if:v2_dk_이름==1 로 카드를 띄운다.
/// </summary>
public static class MolakDeck
{
    public struct Card { public string Id; public float W; public string Cond; }
    static readonly Dictionary<string, List<Card>> cache = new Dictionary<string, List<Card>>();

    public static List<Card> Load (string script)
    {
        List<Card> list;
        if (cache.TryGetValue(script, out list)) return list;
        list = new List<Card>();
        var ta = Resources.Load<TextAsset>("MolakNani/" + script);
        if (ta != null)
            foreach (var raw in ta.text.Split('\n'))
            {
                var l = raw.Trim();
                if (!l.StartsWith(";")) continue;
                l = l.TrimStart(';').Trim();
                if (!l.StartsWith("@card ")) continue;
                var p = l.Substring(6).Split(new[] { '|' }, 3);   // 조건식 안의 || 를 지키려고: 이름|무게|나머지 → 나머지의 마지막 | 뒤가 메모
                if (p.Length < 2) continue;
                if (p.Length > 2) { int li = p[2].LastIndexOf('|'); if (li >= 0) p[2] = p[2].Substring(0, li); }
                float w; float.TryParse(p[1].Trim(), System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out w);
                list.Add(new Card { Id = p[0].Trim(), W = w, Cond = p.Length > 2 ? p[2].Trim() : "" });
            }
        else Debug.LogWarning("[덱] 대본을 못 찾음: " + script);
        cache[script] = list;
        return list;
    }

    public static List<string> Draw (string script, int n)
    {
        var all = Load(script);
        var pool = new List<Card>();
        foreach (var c in all)
        {
            MolakStats.Set("v2_dk_" + c.Id, 0f);
            bool ok;
            try { ok = MolakExpr.True(c.Cond); } catch (System.Exception e) { Debug.LogWarning("[덱] 조건 오류 " + c.Id + ": " + e.Message); ok = false; }
            if (ok && c.W > 0f) pool.Add(c);
        }
        var got = new List<string>();
        while (got.Count < n && pool.Count > 0)
        {
            float sum = 0f; foreach (var c in pool) sum += c.W;
            float r = Random.Range(0f, sum); int k = pool.Count - 1;
            for (int i = 0; i < pool.Count; i++) { r -= pool[i].W; if (r <= 0f) { k = i; break; } }
            got.Add(pool[k].Id); MolakStats.Set("v2_dk_" + pool[k].Id, 1f); pool.RemoveAt(k);
        }
        return got;
    }

    public static void Play (string id)
    {
        MolakStats.Set("v2_dp_" + id, MolakStats.Get("v2_dp_" + id) + 1f);
        MolakStats.Set("v2_dd_" + id, MolakStats.Get("v2_day"));
    }
}

/// <summary>@deck draw:3 / @deck play:이름 — MolakDeck 참고.</summary>
[Alias("deck")]
public class DeckCommand : Command
{
    public IntegerParameter Draw;
    public StringParameter Play;
    public StringParameter From;   // 덱이 적힌 대본(비우면 V2_NAKSU)

#pragma warning disable CS1998
    public override async Awaitable Execute (ExecutionContext ctx)
#pragma warning restore CS1998
    {
        string script = Assigned(From) && !string.IsNullOrEmpty(From.Value) ? From.Value : "V2_NAKSU";
        if (Assigned(Play) && !string.IsNullOrEmpty(Play.Value)) MolakDeck.Play(Play.Value);
        if (Assigned(Draw)) MolakDeck.Draw(script, Mathf.Max(1, Draw.Value));
    }
}
