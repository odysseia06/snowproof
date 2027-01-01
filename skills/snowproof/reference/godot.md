# Building in Godot 4

The project's own conventions come first: some games want every control in a scene and all colours in one theme, others build in code. Follow what is there. Facts below were checked in a running Godot 4.9 development build. Look up anything you are unsure of in the class reference of the project's version.

## Controls or drawing

| Use | For |
|---|---|
| Controls and containers | Text, lists, buttons, anything clicked, focused, scrolled or translated |
| `_draw()` on a `Control` | Maps, graphs, gauges, dials, marks that follow the world, many small shapes |

Containers do layout, focus, wrapping and minimum sizes for you. Drawn text has none of that, and tests and capture tools can't find it. When you do draw:

- Call `queue_redraw()` when something changed, not every frame.
- Return the real size from `_get_minimum_size()`, and call `update_minimum_size()` when it changes.
- The position given to `draw_string()` is the baseline, not the top. Measure with the same font and size you draw with.
- Keep the rectangles you drew, and use the same ones for clicks.
- Keep three things apart where you can: reading the game's state, working out positions, drawing. Then a new look can't change what the interface says.

## One place for the look

Put colours, fonts, sizes and boxes in a `Theme`, with type variations (`theme_type_variation`) for special cases, or in one script of constants if the interface is drawn. A colour written in five files will be wrong in one of them after the next change.

## Scaling

With stretch mode `canvas_items` and aspect `expand`, sizes in scripts are in canvas units, not screen pixels. The scale is the smaller of window width ÷ base width and window height ÷ base height. The base is `display/window/size/viewport_width` and `viewport_height`. If the project doesn't set them, it is **1152x648**.

| Window | Base 1152x648: scale, canvas | Base 1920x1080: scale, canvas |
|---|---|---|
| 1280x720 | 1.11, 1152x648 | 0.67, 1920x1080 |
| 1920x1080 | 1.67, 1152x648 | 1.0, 1920x1080 |
| 2560x1080 | 1.67, 1536x648 | 1.0, 2560x1080 |
| 3440x1440 | 2.22, 1548x648 | 1.33, 2580x1080 |

- Read the project's stretch settings first. If the mode is missing in a project made before Godot 4.7, it is `disabled`: nothing scales, and text on a 4K screen is tiny.
- Check the text height in real pixels at the smallest window. A size that looks generous on a 1920 base loses a third at 720p.
- On an ultrawide, only the width grows. Anchor to edges or the centre, and hold reading parts in a centred area with a maximum width. Never place by a fixed x.
- Give players a size setting through `get_window().content_scale_factor`, and test it at the smallest window, where it runs out of room first.
- Fonts are drawn again at the final scale in `canvas_items`, so they stay sharp. Pictures shown smaller than their file need mipmaps turned on at import, and a texture filter that uses them.

## Text

- A `Label` doesn't wrap until `autowrap_mode` is set and it has a width. With `clip_text` or an overrun setting it cuts silently. `measure.py` reports both.
- For text on the world, set `outline_size` and `font_outline_color`. An outline wider than half the font size may not close.
- For figures that don't shake, make a `FontVariation` with the OpenType feature `tnum`, if the font has it.
- Check that the font has every letter the game's languages need, with `font.has_char()`. For Turkish: ı İ ş Ş ğ Ğ ç Ç ö Ö ü Ü.
- `"istif".to_upper()` gives `ISTIF`, which is wrong in Turkish. `TextServerManager.get_primary_interface().string_to_upper("istif", "tr")` gives `İSTİF`.
- Put text through `tr()` if the game is translated. Keep numbers and units out of joined sentences.

## Keys on the player's keyboard

Bind game keys by place (`physical_keycode`), so the hands do the same on every keyboard. Then ask the keyboard what that key is called. A letter typed into the text is wrong for most of the world.

```gdscript
## The name printed on the key at a place on the keyboard, named after a US one.
static func key_label(place: Key) -> String:
	if DisplayServer.get_name() == "headless":
		return OS.get_keycode_string(place)  # There is no keyboard to ask.
	var label := DisplayServer.keyboard_get_label_from_physical(place)
	# Godot gives I for both the dotless and the dotted i of a Turkish keyboard.
	if label == KEY_I and DisplayServer.keyboard_get_keycode_from_physical(place) != KEY_I:
		return "İ"
	# Otherwise punctuation comes out as a word: Comma, QuoteDbl, Asterisk.
	if label > KEY_SPACE and label < KEY_SPECIAL:
		return String.chr(label)
	return OS.get_keycode_string(label)
```

What a Turkish Q keyboard gives for places named after a US one:

| Place | Key | Place | Key |
|---|---|---|---|
| `KEY_SEMICOLON` | Ş | `KEY_BACKSLASH` | , |
| `KEY_APOSTROPHE` | İ | `KEY_COMMA` | Ö |
| `KEY_BRACKETLEFT` | Ğ | `KEY_PERIOD` | Ç |
| `KEY_BRACKETRIGHT` | Ü | `KEY_SLASH` | . |
| `KEY_QUOTELEFT` | " | `KEY_MINUS`, `KEY_EQUAL` | *, - |

- Read the label when you show it, because the player can switch keyboards while playing.
- Make the key cap as wide as its text. "Left mouse" and "Space" are longer than "E".
- If keys can be changed in settings, read the action's current binding.
- Compare a pressed key by action or by place, never by the letter on its label.

## Who gets the input

Godot offers an event in this order until somebody takes it: `_input`, then controls (`_gui_input`), `_shortcut_input`, `_unhandled_key_input`, `_unhandled_input`. World controls belong in `_unhandled_input`, so the interface can take events first.

What goes wrong most:

- **Polling goes around the interface.** `Input.is_action_pressed()` in `_process` still says yes while a screen has the key. `accept_event()` doesn't change that. Ask whether the player has control before polling.
- **The wheel leaks.** A control with `mouse_filter = STOP` stops clicks, but the wheel still reaches `_unhandled_input`, because `mouse_force_pass_scroll_events` is on by default. Turn it off on the root of an open screen.
- **A full-screen control eats clicks.** A plain `Control` starts with `STOP`. Set the HUD's root and everything that only shows something to `IGNORE`.
- **The key that closes a screen acts twice.** Take the event when it closes something, and check that the world ignores the release.
- **Focus is lost.** When a list is built again, the focused control is gone and the keyboard stops working. Update the rows in place, or give focus back to the same item.
- **Menus stop with the game.** A menu that must work while the tree is paused needs `process_mode = PROCESS_MODE_ALWAYS` or `WHEN_PAUSED`.
- **The mouse mode.** Write down which mode each screen sets and who sets it back. Two screens closed in the wrong order leave the cursor free or trapped.

## Keeping up with the game

- Listen to signals, or refresh a few times a second. Most readings don't need every frame.
- Change a label's text only when it differs.
- Remember a selection by the thing's id, not its row number.
- Measure the cost if you draw a lot. Compare frame time with the interface shown and hidden.

## Taking pictures

`capture.gd` needs a window and a moments file that belongs to the game. Copy `scripts/moments_example.gd` and change it. Then:

```powershell
godot --path <game> --script <skill>/scripts/capture.gd -- --moments <moments.gd> --out <folder>
```

It loads the game once, takes every moment at 1280x720, 1920x1080 and 2560x1080 (`--sizes` changes that), and writes only to `--out`.

- `capture.gd` names none of the game's classes, because it compiles before the autoloads exist. The moments file is read afterwards and can use them.
- It stops time while it takes the pictures, shaders included. If the game sets time itself, freeze that in the moments file too.
- List the colours of drawn text in `inks()`, or that text isn't measured.
- Use a throwaway save slot in `start()`. Settings in `user://` are shared with the player's own game, so don't change any.
- A window larger than the desktop may come out smaller. The script then says so. Use a smaller size of the same shape.
- Headless tests have no keyboard, no picture and no captured mouse. They prove rules, never looks.
