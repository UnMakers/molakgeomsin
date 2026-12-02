using System.Collections;
using System.Linq;
using MolakVn;
using UnityEngine;

/// 짧은 플레이 영상용: 타이틀 → 처음부터 → 자동 읽기, 선택지는 잠깐 보여 준 뒤 고른다. 프레임을 JPG로 남긴다(편집기 전용 도구).
public class MolakVideoRec : MonoBehaviour
{
    public static string Status = "idle";
    public static int Frames;
    /// <summary>비우면 타이틀의 「처음부터」, 「V2_05」·「V2_05#Grab」이면 그 자리부터.</summary>
    public static string StartAt = "";
    static MolakVideoRec inst;
    string dir; float fps, total, titleSec; string[] picks; int pickAt;

    public static void Run (string outDir, float fps, float seconds, float titleSeconds, string pickList)
    {
        if (inst == null) { var go = new GameObject("MolakVideoRec"); DontDestroyOnLoad(go); inst = go.AddComponent<MolakVideoRec>(); }
        inst.StopAllCoroutines();
        inst.dir = outDir; inst.fps = fps; inst.total = seconds; inst.titleSec = titleSeconds;
        inst.picks = (pickList ?? "").Split('|').Where(s => s.Length > 0).ToArray(); inst.pickAt = 0;
        System.IO.Directory.CreateDirectory(outDir);
        foreach (var f in System.IO.Directory.GetFiles(outDir, "f_*.jpg")) System.IO.File.Delete(f);
        Frames = 0; Status = "run";
        inst.StartCoroutine(inst.Capture());
        inst.StartCoroutine(inst.Drive());
    }

    IEnumerator Capture ()
    {
        float t0 = Time.realtimeSinceStartup, next = t0; int lastSpans = MolakTextFx.SpansAdded;
        System.IO.File.WriteAllText(System.IO.Path.Combine(dir, "fx.txt"), "");
        var eof = new WaitForEndOfFrame();
        while (Status == "run")
        {
            yield return eof;
            float now = Time.realtimeSinceStartup;
            if (now - t0 > total) { Status = "done"; yield break; }
            if (now < next) continue;
            // 늦어진 만큼 같은 장을 여러 번 적어 실제 시간을 지킨다
            if (MolakTextFx.SpansAdded != lastSpans) { lastSpans = MolakTextFx.SpansAdded; System.IO.File.AppendAllText(System.IO.Path.Combine(dir, "fx.txt"), Frames + " " + MolakTextFx.LastSpan + "\n"); }
            var tex = ScreenCapture.CaptureScreenshotAsTexture();
            var jpg = tex.EncodeToJPG(88); Destroy(tex);
            while (next <= now) { System.IO.File.WriteAllBytes(System.IO.Path.Combine(dir, "f_" + (Frames++).ToString("00000") + ".jpg"), jpg); next += 1f / fps; }
        }
    }

    IEnumerator Drive ()
    {
        var sp = Engine.GetService<IScriptPlayer>();
        yield return new WaitForSecondsRealtime(titleSec);
        // 「처음부터」
        MolakBlackout.Auto = true;
        var title = FindAnyObjectByType<MolakTitle>();
        MolakStoryBook.RestoreGlobals(); MolakStats.Set("g_storypick", 0f); MolakStats.Set("g_storyroute", 0f);
        if (string.IsNullOrEmpty(StartAt))
        {
            var wake = typeof(MolakTitle).GetMethod("Wake", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
            wake.Invoke(title, new object[] { sp, Engine.GetService<IStateManager>(), Time.realtimeSinceStartup });
        }
        else
        {
            string at = StartAt; int h = at.IndexOf('#');
            Engine.GetService<IStateManager>().ResetState(new string[0], () => h < 0
                ? ScriptTrackExtensions.LoadAndPlay(sp.MainTrack, at)
                : ScriptTrackExtensions.LoadAndPlayAtLabel(sp.MainTrack, at.Substring(0, h), at.Substring(h + 1)));
        }
        float idle = Time.realtimeSinceStartup; int lastLine = -1;
        while (Status == "run")
        {
            yield return null;
            var tr = sp.MainTrack;
            if (!MolakPlayMode.Auto) MolakPlayMode.SetAuto(true);
            int li = tr.PlaybackSpot.LineIndex;
            if (li != lastLine) { lastLine = li; idle = Time.realtimeSinceStartup; }
            if (tr.Playing && Time.realtimeSinceStartup - idle < 12f) continue;
            var btns = FindObjectsByType<MolakVn.UI.ChoiceHandlerButton>(FindObjectsInactive.Exclude, FindObjectsSortMode.None)
                .Where(b => b.isActiveAndEnabled && !b.Choice.Locked && b.GetComponent<UnityEngine.UI.Button>() != null && b.GetComponent<UnityEngine.UI.Button>().interactable).ToArray();
            if (btns.Length > 0)
            {
                yield return new WaitForSecondsRealtime(2.2f);   // 선택지를 읽을 틈
                var labels = btns.Select(b => b.GetComponentInChildren<TMPro.TMP_Text>(true)?.text ?? "").ToArray();
                int k = 0;
                if (pickAt < picks.Length) { int hit = System.Array.FindIndex(labels, l => l.Contains(picks[pickAt])); if (hit >= 0) k = hit; pickAt++; }
                if (btns[k] != null) btns[k].GetComponent<UnityEngine.UI.Button>().onClick.Invoke();
                idle = Time.realtimeSinceStartup;
                continue;
            }
            if (Time.realtimeSinceStartup - idle > 3.5f)   // 누르기를 기다리는 연출(먹 화면 등)
            {
                MolakBlackout.Release();
                sp.SetSkip(true); yield return null; sp.SetSkip(false);
                idle = Time.realtimeSinceStartup;
            }
        }
        MolakPlayMode.SetAuto(false);
    }
}
