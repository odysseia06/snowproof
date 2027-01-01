# Measuring in another engine

`measure.py` and `sheet.py` only read files. Any engine, or a person with a screenshot key, can make them.

Make one folder for each picture size, named `1920x1080`. Put four files in it for each moment:

| File | Holds |
|---|---|
| `<moment>.on.png` | The view with the interface shown |
| `<moment>.off.png` | The same frame with the interface hidden |
| `<moment>.off2.png` | Hidden again, a little later |
| `<moment>.json` | What was staged, and where the text stands |

Stop the world first, moving grass and water included. The two hidden pictures show how much still moves, and those pixels are left out. If you can only hide the interface once, copy `off.png` to `off2.png`, and expect false alarms wherever the world moved.

Save PNG at the real size. A scaled or JPEG picture changes the numbers.

```json
{
  "moment": "walk_snow",
  "light": "snow",
  "about": "Walking over snow at noon",
  "size": [1920, 1080],
  "inks": [[244, 247, 244]],
  "texts": [
    {
      "path": "HUD/Prompt",
      "text": "Open",
      "box": [910, 720, 64, 28],
      "height": 28,
      "color": [244, 247, 244, 255],
      "cut": false,
      "outside": false
    }
  ]
}
```

- `box` is x, y, width and height in picture pixels, from the top left corner.
- `height` runs from the top of the tallest letter to the bottom of the lowest, as the font gives it.
- `cut` means the text doesn't fit its own box. `outside` means a part of it is beyond the screen or its panel.
- `inks` lists the colours of text you can't describe in `texts`. The script then looks for those colours in the picture. Both lists may be empty.

With `"texts": []` and a few colours in `inks`, two screenshots are enough for a first look.
