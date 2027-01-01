// Snowproof for Unity: stages the moments of a plan in the running game and saves what was drawn.
// Reads UI Toolkit, uGUI and TextMeshPro. Put this file anywhere under Assets, and a stage of your own beside it
// (StreamExample.cs shows one). Then start a development build, or the scene in the editor, with:
//
//   Game.exe -snowproof <plan.json> -popupwindow
//
// Without -snowproof this file does nothing. Exit code 0: all pictures saved. 1: something failed, and the log says what.
// It needs a real window: with -batchmode or -nographics Unity draws nothing.
using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using TMPro;
using UnityEngine;
using UnityEngine.UIElements;

/// One thing of layer 1 that is on screen now. Node is a VisualElement, a GameObject or a Component.
public struct SnowproofMark
{
    public string Id, State, Key, Says;
    public object Node;
    public SnowproofMark(string id, object node, string state = "normal", string key = "", string says = null)
    { Id = id; Node = node; State = state; Key = key; Says = says; }
}

/// What your game has to provide. `moment` is one entry of the plan, as it stands in the scenario files.
public interface ISnowproofStage
{
    IEnumerator Begin();                                        // Load the scene, with a fixed seed and a throwaway save.
    IEnumerator Stage(Dictionary<string, object> moment);       // Put the game into this moment.
    IEnumerable<SnowproofMark> Marks();                         // What is on screen now.
    void Hide(bool hidden);                                     // The whole interface, for the second picture.
    IEnumerable<KeyValuePair<string, Vector2>> World();         // Points in the world, 0 to 1 from the top left. May be empty.
}

/// Optional, on the same class: what the game did because of the moment's last step, such as "moored".
public interface ISnowproofEvents { IEnumerable<string> Events(); }

public class SnowproofCapture : MonoBehaviour
{
    public static ISnowproofStage Stage;
    const int SettleFrames = 12;
    bool failed;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
    static void Look()
    {
        string plan = Argument("-snowproof");
        if (plan == null) return;
        var host = new GameObject("Snowproof");
        DontDestroyOnLoad(host);
        host.AddComponent<SnowproofCapture>().StartCoroutine(host.GetComponent<SnowproofCapture>().Run(plan));
    }

    IEnumerator Run(string path)
    {
        Application.runInBackground = true;
        if (Stage == null) { Fail("Nobody set SnowproofCapture.Stage. See StreamExample.cs."); Finish(); yield break; }
        var plan = (Dictionary<string, object>)new Json(File.ReadAllText(path)).Value();
        yield return Stage.Begin();
        foreach (Dictionary<string, object> moment in (List<object>)plan["moments"])
        {
            yield return Stage.Stage(moment);
            for (int i = 0; i < SettleFrames; i++) yield return null;
            foreach (List<object> size in (List<object>)plan["sizes"])
            {
                int width = Convert.ToInt32(size[0]), height = Convert.ToInt32(size[1]);
                Screen.SetResolution(width, height, FullScreenMode.Windowed);
                for (int i = 0; i < 60 && (Screen.width != width || Screen.height != height); i++) yield return null;
                for (int i = 0; i < SettleFrames; i++) yield return null;
                if (Screen.width != width || Screen.height != height)
                { Fail($"The window became {Screen.width}x{Screen.height} instead of {width}x{height}. Use a smaller size of the same shape."); continue; }
                yield return Take(moment, Path.Combine((string)plan["out"], $"{width}x{height}"));
            }
        }
        Finish();
    }

    IEnumerator Take(Dictionary<string, object> moment, string folder)
    {
        // Stop the world, so the pictures differ only by the interface.
        float speed = Time.timeScale;
        Time.timeScale = 0;
        Directory.CreateDirectory(folder);
        string path = Path.Combine(folder, (string)moment["name"]);
        yield return new WaitForEndOfFrame();
        Save(path + ".on.png");
        var elements = new List<object>();
        var texts = new List<object>();
        foreach (var mark in Stage.Marks())
        {
            var found = new List<Dictionary<string, object>>();
            if (!Read(mark, found, out Rect box)) continue;
            foreach (var text in found) text["element"] = mark.Id;
            texts.AddRange(found);
            elements.Add(new Dictionary<string, object> { ["id"] = mark.Id, ["box"] = Box(box), ["state"] = mark.State, ["key"] = mark.Key,
                ["says"] = mark.Says ?? string.Join(" ", found.Select(t => t["text"])) });
        }
        Stage.Hide(true);
        yield return null;
        yield return new WaitForEndOfFrame();
        Save(path + ".off.png");
        yield return null;
        yield return new WaitForEndOfFrame();
        Save(path + ".off2.png");
        Stage.Hide(false);
        var record = new Dictionary<string, object> {
            ["moment"] = moment["name"], ["light"] = Get(moment, "light"), ["about"] = Get(moment, "about"), ["size"] = new List<object> { Screen.width, Screen.height },
            ["world"] = Stage.World().ToDictionary(p => p.Key, p => (object)new List<object> { p.Value.x, p.Value.y }),
            ["elements"] = elements, ["inks"] = new List<object>(), ["texts"] = texts };
        if (Stage is ISnowproofEvents told) record["events"] = told.Events().Cast<object>().ToList();
        File.WriteAllText(path + ".json", Json.Write(record));
        Debug.Log($"Snowproof: {path}, {elements.Count} elements, {texts.Count} texts");
        Time.timeScale = speed;
        yield return null;
    }

    static void Save(string path)
    {
        var picture = ScreenCapture.CaptureScreenshotAsTexture();
        // Without this the alpha of the interface ends up in the file and the letters look washed out.
        var flat = new Texture2D(picture.width, picture.height, TextureFormat.RGB24, false);
        flat.SetPixels32(picture.GetPixels32());
        File.WriteAllBytes(path, flat.EncodeToPNG());
        Destroy(picture);
        Destroy(flat);
    }

    // ---- Reading one marked thing ----

    static bool Read(SnowproofMark mark, List<Dictionary<string, object>> texts, out Rect box)
    {
        box = default;
        if (mark.Node is VisualElement element)
        {
            if (element.panel == null || !Seen(element)) return false;
            float scale = Screen.height / element.panel.visualTree.worldBound.height;
            box = Scaled(element.worldBound, scale);
            element.Query<TextElement>().ForEach(text => Add(texts, text, scale));
            return true;
        }
        var thing = mark.Node is Component component ? component.gameObject : mark.Node as GameObject;
        if (thing == null || !thing.activeInHierarchy || !(thing.transform is RectTransform place)) return false;
        box = OnScreen(place, place.rect);
        foreach (var text in thing.GetComponentsInChildren<TMP_Text>()) Add(texts, text);
        foreach (var text in thing.GetComponentsInChildren<UnityEngine.UI.Text>()) Add(texts, text);
        return true;
    }

    static bool Seen(VisualElement element)
    {
        for (var up = element; up != null; up = up.parent)
            if (up.resolvedStyle.display == DisplayStyle.None || up.resolvedStyle.visibility == Visibility.Hidden || up.resolvedStyle.opacity < 0.05f) return false;
        return true;
    }

    static void Add(List<Dictionary<string, object>> texts, TextElement text, float scale)
    {
        if (string.IsNullOrWhiteSpace(text.text) || !Seen(text)) return;
        var style = text.resolvedStyle;
        Rect room = text.contentRect;
        bool wraps = style.whiteSpace == WhiteSpace.Normal || style.whiteSpace == WhiteSpace.PreWrap;
        Vector2 size = text.MeasureTextSize(text.text, wraps ? room.width : 0, wraps ? VisualElement.MeasureMode.AtMost : VisualElement.MeasureMode.Undefined, 0, VisualElement.MeasureMode.Undefined);
        string align = style.unityTextAlign.ToString();
        float x = align.EndsWith("Right") ? room.xMax - size.x : align.EndsWith("Center") ? room.center.x - size.x / 2 : room.xMin;
        float y = align.StartsWith("Lower") ? room.yMax - size.y : align.StartsWith("Middle") ? room.center.y - size.y / 2 : room.yMin;
        float alpha = style.color.a;
        for (VisualElement up = text; up != null; up = up.parent) alpha *= up.resolvedStyle.opacity;
        Rect ink = Scaled(text.LocalToWorld(new Rect(x, y, size.x, size.y)), scale);
        bool cut = size.x > room.width + 1.5f || size.y > room.height + style.fontSize * 0.3f;
        for (VisualElement up = text.parent; up != null && !cut; up = up.parent)
            // Unity doesn't tell which USS rule clips, so this knows inline styles and the frame of a ScrollView.
            if (up.style.overflow == Overflow.Hidden || up.ClassListContains("unity-scroll-view__content-viewport")) cut = !Holds(Scaled(up.worldBound, scale), ink);
        texts.Add(Entry(text.text, ink, style.fontSize * 0.95f * scale, style.color, alpha, cut));
    }

    static void Add(List<Dictionary<string, object>> texts, TMP_Text text)
    {
        text.ForceMeshUpdate();
        if (string.IsNullOrWhiteSpace(text.GetParsedText()) || !text.isActiveAndEnabled) return;
        Bounds ink = text.textBounds;
        Rect box = OnScreen(text.rectTransform, new Rect(ink.min, ink.size));
        float scale = OnScreen(text.rectTransform, new Rect(0, 0, 100, 100)).height / 100;
        texts.Add(Entry(text.GetParsedText(), box, text.fontSize * 0.95f * scale, text.color, text.color.a * text.canvasRenderer.GetInheritedAlpha(), text.isTextOverflowing || text.isTextTruncated));
    }

    static void Add(List<Dictionary<string, object>> texts, UnityEngine.UI.Text text)
    {
        if (string.IsNullOrWhiteSpace(text.text) || !text.isActiveAndEnabled) return;
        Rect room = text.rectTransform.rect;
        Rect ink = new Rect(text.cachedTextGenerator.rectExtents.position / text.pixelsPerUnit, text.cachedTextGenerator.rectExtents.size / text.pixelsPerUnit);
        float scale = OnScreen(text.rectTransform, new Rect(0, 0, 100, 100)).height / 100;
        bool cut = text.cachedTextGenerator.characterCountVisible < text.text.Length || text.preferredHeight > room.height + 1 && text.verticalOverflow == VerticalWrapMode.Truncate;
        texts.Add(Entry(text.text, OnScreen(text.rectTransform, ink), text.fontSize * 0.95f * scale, text.color, text.color.a * text.canvasRenderer.GetInheritedAlpha(), cut));
    }

    static Dictionary<string, object> Entry(string text, Rect box, float height, Color color, float alpha, bool cut)
    {
        Color32 ink = color;
        return new Dictionary<string, object> { ["text"] = string.Join(" ", text.Split(default(char[]), StringSplitOptions.RemoveEmptyEntries)), ["box"] = Box(box), ["height"] = height,
            ["color"] = new List<object> { ink.r, ink.g, ink.b, 255 }, ["alpha"] = alpha, ["cut"] = cut, ["outside"] = !Holds(new Rect(0, 0, Screen.width, Screen.height), box) };
    }

    static bool Holds(Rect big, Rect small) => small.xMin >= big.xMin - 1.5f && small.yMin >= big.yMin - 1.5f && small.xMax <= big.xMax + 1.5f && small.yMax <= big.yMax + 1.5f;
    static Rect Scaled(Rect r, float scale) => new Rect(r.position * scale, r.size * scale);
    static List<object> Box(Rect r) => new List<object> { r.x, r.y, r.width, r.height };

    /// Where a rectangle of a RectTransform stands in the picture, measured from the top left.
    static Rect OnScreen(RectTransform place, Rect local)
    {
        var canvas = place.GetComponentInParent<Canvas>().rootCanvas;
        var camera = canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : canvas.worldCamera;
        var corners = new[] { local.min, local.max, new Vector2(local.xMin, local.yMax), new Vector2(local.xMax, local.yMin) }
            .Select(p => RectTransformUtility.WorldToScreenPoint(camera, place.TransformPoint(p))).ToArray();
        return Rect.MinMaxRect(corners.Min(p => p.x), Screen.height - corners.Max(p => p.y), corners.Max(p => p.x), Screen.height - corners.Min(p => p.y));
    }

    // ---- Small things ----

    static object Get(Dictionary<string, object> from, string name) => from.TryGetValue(name, out object found) && found != null ? found : "";
    static string Argument(string name)
    {
        var all = Environment.GetCommandLineArgs();
        int at = Array.IndexOf(all, name);
        return at >= 0 && at + 1 < all.Length ? all[at + 1] : null;
    }
    void Fail(string problem) { failed = true; Debug.LogError("Snowproof: " + problem); }
    void Finish()
    {
#if UNITY_EDITOR
        UnityEditor.EditorApplication.ExitPlaymode();
#else
        Application.Quit(failed ? 1 : 0);
#endif
    }

    /// Unity's own JsonUtility can't read a dictionary, and scenarios are made of them.
    class Json
    {
        readonly string text;
        int at;
        public Json(string text) { this.text = text; }
        void Skip() { while (at < text.Length && (char.IsWhiteSpace(text[at]) || text[at] == ',' || text[at] == ':')) at++; }
        public object Value()
        {
            Skip();
            char c = text[at];
            if (c == '{') { at++; var all = new Dictionary<string, object>(); for (Skip(); text[at] != '}'; Skip()) { string name = Word(); all[name] = Value(); } at++; return all; }
            if (c == '[') { at++; var all = new List<object>(); for (Skip(); text[at] != ']'; Skip()) all.Add(Value()); at++; return all; }
            if (c == '"') return Word();
            int from = at;
            while (at < text.Length && ",]}\n\r\t ".IndexOf(text[at]) < 0) at++;
            string bare = text.Substring(from, at - from);
            return bare == "true" ? true : bare == "false" ? false : bare == "null" ? null : (object)double.Parse(bare, CultureInfo.InvariantCulture);
        }
        string Word()
        {
            Skip();
            var word = new StringBuilder();
            for (at++; text[at] != '"'; at++)
            {
                if (text[at] != '\\') { word.Append(text[at]); continue; }
                char c = text[++at];
                if (c == 'u') { word.Append((char)Convert.ToInt32(text.Substring(at + 1, 4), 16)); at += 4; }
                else word.Append(c == 'n' ? '\n' : c == 't' ? '\t' : c == 'r' ? '\r' : c);
            }
            at++;
            return word.ToString();
        }
        public static string Write(object value)
        {
            switch (value)
            {
                case null: return "null";
                case bool yes: return yes ? "true" : "false";
                case string word: return "\"" + string.Concat(word.Select(c => c == '"' || c == '\\' ? "\\" + c : c < ' ' ? $"\\u{(int)c:x4}" : c.ToString())) + "\"";
                case IDictionary all: return "{" + string.Join(",", all.Keys.Cast<object>().Select(k => Write(k.ToString()) + ":" + Write(all[k]))) + "}";
                case IEnumerable all: return "[" + string.Join(",", all.Cast<object>().Select(Write)) + "]";
                default: return Convert.ToString(value, CultureInfo.InvariantCulture);
            }
        }
    }
}
