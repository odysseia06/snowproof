// The stage SnowproofCapture needs, for one game. This one runs on its own in an empty project.
// Copy it and replace every part: load your real scene, put the game into the moment the way its own tests do,
// and point each mark at the real element. Water is drawn with UI Toolkit here and the offer with uGUI, to show both.
using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UIElements;

public class StreamExample : ISnowproofStage
{
    Label water;
    UIDocument document;
    Canvas canvas;
    RectTransform strain;
    TextMeshProUGUI offer;
    bool blocked;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
    static void Register() => SnowproofCapture.Stage = new StreamExample();

    public IEnumerator Begin()
    {
        // In a real game: Random.InitState(1), a throwaway save slot, then load the main scene and wait until it has settled.
        var camera = new GameObject("Camera").AddComponent<Camera>();
        camera.clearFlags = CameraClearFlags.SolidColor;
        camera.backgroundColor = new Color32(58, 90, 72, 255);

        var settings = ScriptableObject.CreateInstance<PanelSettings>();
        settings.themeStyleSheet = Resources.Load<ThemeStyleSheet>("Theme");
        settings.scaleMode = PanelScaleMode.ScaleWithScreenSize;
        settings.referenceResolution = new Vector2Int(1920, 1080);
        settings.screenMatchMode = PanelScreenMatchMode.Expand;
        document = new GameObject("Water").AddComponent<UIDocument>();
        document.panelSettings = settings;
        water = new Label { style = { position = Position.Absolute, left = 40, bottom = 40, fontSize = 30, color = Color.white, backgroundColor = new Color(0.06f, 0.08f, 0.09f), paddingLeft = 12, paddingRight = 12, paddingTop = 8, paddingBottom = 8 } };
        document.rootVisualElement.Add(water);

        canvas = new GameObject("Offers").AddComponent<Canvas>();
        canvas.renderMode = RenderMode.ScreenSpaceOverlay;
        var scaler = canvas.gameObject.AddComponent<UnityEngine.UI.CanvasScaler>();
        scaler.uiScaleMode = UnityEngine.UI.CanvasScaler.ScaleMode.ScaleWithScreenSize;
        scaler.referenceResolution = new Vector2(1920, 1080);
        scaler.screenMatchMode = UnityEngine.UI.CanvasScaler.ScreenMatchMode.Expand;
        var plate = new GameObject("Strain").AddComponent<UnityEngine.UI.Image>();
        plate.color = new Color32(16, 20, 24, 255);
        strain = plate.rectTransform;
        strain.SetParent(canvas.transform, false);
        strain.anchorMin = strain.anchorMax = strain.pivot = new Vector2(0.5f, 0);
        strain.anchoredPosition = new Vector2(0, 202);
        strain.sizeDelta = new Vector2(480, 84);
        offer = new GameObject("Text").AddComponent<TextMeshProUGUI>();
        offer.rectTransform.SetParent(strain, false);
        offer.rectTransform.sizeDelta = new Vector2(456, 80);
        offer.fontSize = 28;
        offer.alignment = TextAlignmentOptions.Center;
        yield return null;
    }

    public IEnumerator Stage(Dictionary<string, object> moment)
    {
        // This project has no game behind it, so it draws what the scenario expects. Yours must not: use moment.state, and let the real rules decide.
        var shows = (Dictionary<string, object>)moment["shows"];
        water.text = "Water " + (shows.TryGetValue("water", out object litres) ? Says(litres) : "0 l");
        strain.gameObject.SetActive(shows.TryGetValue("strain", out object shown));
        if (shown == null) yield break;
        blocked = shown is Dictionary<string, object> all && all.TryGetValue("blocked", out object reason) && reason != null;
        offer.text = "E  " + Says(shown) + (blocked ? "\nNeeds a cloth" : "");
    }

    static string Says(object shown) => shown is Dictionary<string, object> all ? all["says"].ToString() : shown.ToString();

    public IEnumerable<SnowproofMark> Marks()
    {
        yield return new SnowproofMark("hud.water", water);
        yield return new SnowproofMark("hud.strain", strain.gameObject, blocked ? "blocked" : "normal", "E");
    }

    public void Hide(bool hidden)
    {
        document.rootVisualElement.style.display = hidden ? DisplayStyle.None : DisplayStyle.Flex;
        canvas.enabled = !hidden;
    }

    public IEnumerable<KeyValuePair<string, Vector2>> World() { yield break; }
}
