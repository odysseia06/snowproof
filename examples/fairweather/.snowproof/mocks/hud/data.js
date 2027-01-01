// Written by snowproof.py from the design files. Change those instead.
window.SNOWPROOF = {
 "surface": "hud",
 "root": "../../../",
 "elements": {
  "height": {
   "kind": "reading",
   "question": "Am I above the cloud and below the ceiling?",
   "says": "Height in metres, on a scale that also shows the cloud top and the ceiling",
   "source": "game/ship.js:height",
   "appears": "always",
   "hidden": "The height of peaks the pilot hasn't seen",
   "missed": "The ship sinks into cloud and ice"
  },
  "gas": {
   "kind": "reading",
   "question": "How long can I stay up?",
   "says": "Lifting gas left in percent, and whether it is steady or falling",
   "source": "game/ship.js:gasTrend",
   "appears": "always",
   "hidden": "Where the envelope is torn",
   "missed": "The ship comes down"
  },
  "ballast": {
   "kind": "reading",
   "question": "How much weight can I still throw away?",
   "says": "Sacks left, out of eight",
   "source": "game/ship.js:sacks",
   "appears": "always",
   "missed": "Nothing is left to drop when it matters"
  },
  "speed": {
   "kind": "reading",
   "question": "Can I still stop in time?",
   "says": "Speed over the ground in metres a second",
   "source": "game/ship.js:speed",
   "appears": "always",
   "missed": "The ship runs past the mast"
  },
  "wind": {
   "kind": "reading",
   "question": "Which way will I be pushed?",
   "says": "Strength, and the side it comes from as the pilot faces",
   "source": "game/ship.js:wind",
   "appears": "always",
   "missed": "The ship drifts off course"
  },
  "post": {
   "kind": "reading",
   "question": "Where do I have to be, and when?",
   "says": "The next town, how far it is, and minutes early or late, or that no letters are for it",
   "source": "game/ship.js:margin",
   "appears": "always",
   "missed": "Letters arrive late"
  },
  "tear": {
   "kind": "warning",
   "says": "The envelope is torn, and how long the gas will last",
   "source": "game/ship.js:gasLeft",
   "appears": "the envelope is torn",
   "leaves": "the patch holds",
   "missed": "The ship is lost within minutes"
  },
  "sinking": {
   "kind": "warning",
   "says": "Time until the ship is in the cloud",
   "source": "game/ship.js:cloudIn",
   "appears": "the ship sinks faster than half a metre a second above the cloud",
   "leaves": "it stops sinking",
   "missed": "Ice, and no view"
  },
  "patch": {
   "kind": "action",
   "verb": "Patch the tear",
   "input": "patch",
   "gesture": "hold 4 s",
   "source": "game/ship.js:offers",
   "command": "game/ship.js:patch",
   "appears": "the envelope is torn",
   "blocked": {
    "no-canvas": {
     "when": "no canvas is left",
     "says": "No canvas left"
    }
   },
   "results": {
    "done": "the gas stops falling and one canvas is used",
    "cancelled": "let go early and nothing is used"
   }
  },
  "drop-ballast": {
   "kind": "action",
   "verb": "Drop a sack",
   "input": "ballast",
   "gesture": "press",
   "source": "game/ship.js:offers",
   "command": "game/ship.js:dropBallast",
   "appears": "the ship is sinking toward the cloud",
   "blocked": {
    "none-left": {
     "when": "all eight sacks are gone",
     "says": "No sacks left"
    }
   },
   "results": {
    "done": "one sack is gone and the ship rises"
   }
  },
  "throw-line": {
   "kind": "action",
   "verb": "Throw the line",
   "input": "use",
   "gesture": "hold 1 s",
   "source": "game/ship.js:offers",
   "command": "game/ship.js:throwLine",
   "appears": "the mast is within 40 m and the ship isn't moored",
   "blocked": {
    "too-fast": {
     "when": "faster than 3 m/s",
     "says": "Too fast. Slow to 3 m/s"
    }
   },
   "results": {
    "done": "the ship is moored",
    "cancelled": "let go early and the line stays aboard"
   }
  },
  "mast": {
   "kind": "marker",
   "says": "The town's name and the distance to its mast",
   "source": "game/ship.js:mast",
   "appears": "the mast is in view and the ship isn't moored"
  },
  "news": {
   "kind": "notice",
   "says": "What was just done, and the letters handed over",
   "source": "game/ship.js:notice",
   "appears": "a landing or a repair has succeeded",
   "leaves": "after 5 seconds"
  }
 },
 "keys": {
  "use": "E",
  "ballast": "Q",
  "patch": "F",
  "chart": "M",
  "back": "Esc",
  "choose": "A D"
 },
 "layouts": {
  "layout": {
   "surface": "hud",
   "base": [
    1920,
    1080
   ],
   "scale": "smallest",
   "safe": 40,
   "centred": "16:9",
   "clear": [
    820,
    360
   ],
   "regions": {
    "ladder": {
     "at": "left",
     "offset": [
      0,
      -20
     ],
     "size": [
      290,
      620
     ],
     "holds": [
      "height"
     ]
    },
    "course": {
     "at": "top",
     "size": [
      820,
      124
     ],
     "holds": [
      "post"
     ]
    },
    "danger": {
     "at": "top",
     "offset": [
      0,
      140
     ],
     "size": [
      820,
      140
     ],
     "flow": "row",
     "gap": 16,
     "holds": [
      "tear",
      "sinking"
     ]
    },
    "hands": {
     "at": "bottom",
     "offset": [
      0,
      -166
     ],
     "size": [
      900,
      92
     ],
     "flow": "row",
     "gap": 16,
     "holds": [
      "patch",
      "drop-ballast"
     ]
    },
    "ship": {
     "at": "bottom",
     "size": [
      1200,
      150
     ],
     "flow": "row",
     "gap": 14,
     "holds": [
      "wind",
      "speed",
      "gas",
      "ballast"
     ]
    },
    "mooring": {
     "at": "world",
     "beside": "mast",
     "side": "right",
     "offset": [
      46,
      0
     ],
     "size": [
      400,
      180
     ],
     "align": "start",
     "gap": 12,
     "holds": [
      "mast",
      "throw-line"
     ]
    },
    "messages": {
     "at": "top-left",
     "size": [
      470,
      130
     ],
     "holds": [
      "news"
     ]
    }
   }
  },
  "corners": {
   "surface": "hud",
   "base": [
    1920,
    1080
   ],
   "scale": "smallest",
   "safe": 40,
   "centred": "16:9",
   "clear": [
    820,
    420
   ],
   "regions": {
    "course": {
     "at": "bottom-left",
     "size": [
      820,
      124
     ],
     "holds": [
      "post"
     ]
    },
    "ladder": {
     "at": "right",
     "size": [
      290,
      620
     ],
     "holds": [
      "height"
     ]
    },
    "danger": {
     "at": "top",
     "size": [
      820,
      140
     ],
     "flow": "row",
     "gap": 16,
     "holds": [
      "tear",
      "sinking"
     ]
    },
    "hands": {
     "at": "top",
     "offset": [
      0,
      150
     ],
     "size": [
      900,
      92
     ],
     "flow": "row",
     "gap": 16,
     "holds": [
      "patch",
      "drop-ballast"
     ]
    },
    "flight": {
     "at": "bottom-left",
     "offset": [
      0,
      -140
     ],
     "size": [
      600,
      150
     ],
     "flow": "row",
     "gap": 14,
     "holds": [
      "wind",
      "speed"
     ]
    },
    "stores": {
     "at": "bottom-right",
     "size": [
      700,
      150
     ],
     "flow": "row",
     "gap": 14,
     "holds": [
      "gas",
      "ballast"
     ]
    },
    "mooring": {
     "at": "world",
     "beside": "mast",
     "side": "right",
     "offset": [
      46,
      0
     ],
     "size": [
      400,
      180
     ],
     "align": "start",
     "gap": 12,
     "holds": [
      "mast",
      "throw-line"
     ]
    },
    "messages": {
     "at": "top-left",
     "size": [
      470,
      130
     ],
     "holds": [
      "news"
     ]
    }
   }
  }
 },
 "css": "/* Written by snowproof.py from ui/shared/tokens.yaml. Change the design, then run `tokens` again. */\n:root {\n  --paper: #f6eedd;\n  --paper-deep: #e9dcc0;\n  --manila: #e8c98f;\n  --ink: #16264a;\n  --ink-soft: #42527a;\n  --blue: #2257a5;\n  --red: #c32b21;\n  --red-deep: #8f1a14;\n  --refused: #5f6b84;\n  --type-place-font: Josefin Sans;\n  --type-place-weight: 700;\n  --type-place-size: 50px;\n  --type-place-spacing: 0.055;\n  --type-place-case: upper;\n  --type-title-font: Josefin Sans;\n  --type-title-weight: 700;\n  --type-title-size: 32px;\n  --type-title-spacing: 0.05;\n  --type-title-case: upper;\n  --type-label-font: Josefin Sans;\n  --type-label-weight: 700;\n  --type-label-size: 21px;\n  --type-label-spacing: 0.09;\n  --type-label-case: upper;\n  --type-figure-font: Cooper Hewitt;\n  --type-figure-weight: 800;\n  --type-figure-size: 54px;\n  --type-order-font: Cooper Hewitt;\n  --type-order-weight: 800;\n  --type-order-size: 32px;\n  --type-text-font: Cooper Hewitt;\n  --type-text-weight: 700;\n  --type-text-size: 24px;\n  --type-hand-font: Spectral;\n  --type-hand-weight: 600;\n  --type-hand-size: 25px;\n  --type-hand-style: italic;\n  --motion-stamp: 120ms;\n  --motion-cancel: 180ms;\n  --motion-alarm: 220ms;\n}\n",
 "moments": [
  {
   "name": "cruise.steady",
   "scenario": "cruise",
   "step": "steady",
   "about": "Hold the course for Hollin",
   "light": "first light",
   "frame": "frames/morning.webp",
   "state": {
    "height": 1240,
    "gas": 86,
    "sacks": 8,
    "speed": 9,
    "mast": 6200,
    "town": "Hollin",
    "due": 14,
    "bearing": 12,
    "wind": {
     "from": 300,
     "strength": 4
    }
   },
   "steps": [
    {
     "step": "steady",
     "do": "Hold the course for Hollin",
     "state": {
      "height": 1240,
      "gas": 86,
      "sacks": 8,
      "speed": 9,
      "mast": 6200,
      "town": "Hollin",
      "due": 14,
      "bearing": 12,
      "wind": {
       "from": 300,
       "strength": 4
      }
     }
    }
   ],
   "world": {
    "mast": [
     0.6906,
     0.315
    ]
   },
   "shows": {
    "height": {
     "says": "1,240 m",
     "value": 1240
    },
    "gas": {
     "says": [
      "86 %",
      "steady"
     ],
     "value": 86,
     "trend": "steady"
    },
    "ballast": {
     "says": "8 of 8",
     "value": 8
    },
    "speed": {
     "says": "9 m/s",
     "value": 9
    },
    "wind": {
     "says": [
      "4 m/s",
      "from the left"
     ],
     "value": 4,
     "from": 300
    },
    "post": {
     "says": [
      "Hollin",
      "6.2 km",
      "3 min early"
     ],
     "bearing": 12,
     "margin": 3
    },
    "mast": {
     "says": [
      "Hollin",
      "6.2 km"
     ]
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "cruise.no-letters",
   "scenario": "cruise",
   "step": "no-letters",
   "about": "Fly to a town that no letters are for",
   "light": "first light",
   "frame": "frames/morning.webp",
   "state": {
    "height": 1240,
    "gas": 86,
    "sacks": 8,
    "speed": 9,
    "mast": 34000,
    "town": "Ostrel",
    "due": null,
    "bearing": -52,
    "wind": {
     "from": 300,
     "strength": 4
    }
   },
   "steps": [
    {
     "step": "steady",
     "do": "Hold the course for Hollin",
     "state": {
      "height": 1240,
      "gas": 86,
      "sacks": 8,
      "speed": 9,
      "mast": 6200,
      "town": "Hollin",
      "due": 14,
      "bearing": 12,
      "wind": {
       "from": 300,
       "strength": 4
      }
     }
    },
    {
     "step": "no-letters",
     "do": "Fly to a town that no letters are for",
     "state": {
      "mast": 34000,
      "town": "Ostrel",
      "due": null,
      "bearing": -52
     }
    }
   ],
   "world": {
    "mast": [
     0.6906,
     0.315
    ]
   },
   "shows": {
    "height": {
     "says": "1,240 m",
     "value": 1240
    },
    "gas": {
     "says": [
      "86 %",
      "steady"
     ],
     "value": 86,
     "trend": "steady"
    },
    "ballast": {
     "says": "8 of 8",
     "value": 8
    },
    "speed": {
     "says": "9 m/s",
     "value": 9
    },
    "wind": {
     "says": [
      "4 m/s",
      "from the left"
     ],
     "value": 4,
     "from": 300
    },
    "post": {
     "says": [
      "Ostrel",
      "34.0 km",
      "no letters"
     ],
     "bearing": -52,
     "margin": null
    },
    "mast": {
     "says": [
      "Ostrel",
      "34.0 km"
     ]
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "mooring.too-fast",
   "scenario": "mooring",
   "step": "too-fast",
   "about": "Come within 40 m of the mast at 5 m/s",
   "light": "noon on snow",
   "frame": "frames/noon.webp",
   "state": {
    "height": 1840,
    "gas": 78,
    "sacks": 7,
    "speed": 5,
    "mast": 34,
    "town": "Hollin",
    "due": 2,
    "bearing": 20,
    "wind": {
     "from": 8,
     "strength": 6
    },
    "hold": {
     "use": 1
    }
   },
   "steps": [
    {
     "step": "too-fast",
     "do": "Come within 40 m of the mast at 5 m/s",
     "state": {
      "height": 1840,
      "gas": 78,
      "sacks": 7,
      "speed": 5,
      "mast": 34,
      "town": "Hollin",
      "due": 2,
      "bearing": 20,
      "wind": {
       "from": 8,
       "strength": 6
      },
      "hold": {
       "use": 1
      }
     }
    }
   ],
   "world": {
    "mast": [
     0.655,
     0.61
    ]
   },
   "shows": {
    "height": {
     "says": "1,840 m",
     "value": 1840
    },
    "gas": {
     "says": [
      "78 %",
      "steady"
     ],
     "value": 78,
     "trend": "steady"
    },
    "ballast": {
     "says": "7 of 8",
     "value": 7
    },
    "speed": {
     "says": "5 m/s",
     "value": 5
    },
    "wind": {
     "says": [
      "6 m/s",
      "from ahead"
     ],
     "value": 6,
     "from": 8
    },
    "post": {
     "says": [
      "Hollin",
      "34 m",
      "2 min early"
     ],
     "bearing": 20,
     "margin": 2
    },
    "mast": {
     "says": [
      "Hollin",
      "34 m"
     ]
    },
    "throw-line": {
     "says": "Throw the line",
     "blocked": "too-fast"
    }
   },
   "happens": [],
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "mooring.slow-enough",
   "scenario": "mooring",
   "step": "slow-enough",
   "about": "Slow to 2 m/s",
   "light": "noon on snow",
   "frame": "frames/noon.webp",
   "state": {
    "height": 1840,
    "gas": 78,
    "sacks": 7,
    "speed": 2,
    "mast": 21,
    "town": "Hollin",
    "due": 2,
    "bearing": 20,
    "wind": {
     "from": 8,
     "strength": 6
    },
    "hold": {
     "use": 1
    }
   },
   "steps": [
    {
     "step": "too-fast",
     "do": "Come within 40 m of the mast at 5 m/s",
     "state": {
      "height": 1840,
      "gas": 78,
      "sacks": 7,
      "speed": 5,
      "mast": 34,
      "town": "Hollin",
      "due": 2,
      "bearing": 20,
      "wind": {
       "from": 8,
       "strength": 6
      },
      "hold": {
       "use": 1
      }
     }
    },
    {
     "step": "slow-enough",
     "do": "Slow to 2 m/s",
     "state": {
      "speed": 2,
      "mast": 21
     }
    }
   ],
   "world": {
    "mast": [
     0.655,
     0.61
    ]
   },
   "shows": {
    "height": {
     "says": "1,840 m",
     "value": 1840
    },
    "gas": {
     "says": [
      "78 %",
      "steady"
     ],
     "value": 78,
     "trend": "steady"
    },
    "ballast": {
     "says": "7 of 8",
     "value": 7
    },
    "speed": {
     "says": "2 m/s",
     "value": 2
    },
    "wind": {
     "says": [
      "6 m/s",
      "from ahead"
     ],
     "value": 6,
     "from": 8
    },
    "post": {
     "says": [
      "Hollin",
      "21 m",
      "2 min early"
     ],
     "bearing": 20,
     "margin": 2
    },
    "mast": {
     "says": [
      "Hollin",
      "21 m"
     ]
    },
    "throw-line": {
     "says": "Throw the line"
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "mooring.throwing",
   "scenario": "mooring",
   "step": "throwing",
   "about": "Hold the key for 0.6 s",
   "light": "noon on snow",
   "frame": "frames/noon.webp",
   "state": {
    "height": 1840,
    "gas": 78,
    "sacks": 7,
    "speed": 2,
    "mast": 21,
    "town": "Hollin",
    "due": 2,
    "bearing": 20,
    "wind": {
     "from": 8,
     "strength": 6
    },
    "hold": {
     "use": 1
    },
    "throwing": 0.6
   },
   "steps": [
    {
     "step": "too-fast",
     "do": "Come within 40 m of the mast at 5 m/s",
     "state": {
      "height": 1840,
      "gas": 78,
      "sacks": 7,
      "speed": 5,
      "mast": 34,
      "town": "Hollin",
      "due": 2,
      "bearing": 20,
      "wind": {
       "from": 8,
       "strength": 6
      },
      "hold": {
       "use": 1
      }
     }
    },
    {
     "step": "slow-enough",
     "do": "Slow to 2 m/s",
     "state": {
      "speed": 2,
      "mast": 21
     }
    },
    {
     "step": "throwing",
     "do": "Hold the key for 0.6 s",
     "state": {
      "throwing": 0.6
     }
    }
   ],
   "world": {
    "mast": [
     0.655,
     0.61
    ]
   },
   "shows": {
    "height": {
     "says": "1,840 m",
     "value": 1840
    },
    "gas": {
     "says": [
      "78 %",
      "steady"
     ],
     "value": 78,
     "trend": "steady"
    },
    "ballast": {
     "says": "7 of 8",
     "value": 7
    },
    "speed": {
     "says": "2 m/s",
     "value": 2
    },
    "wind": {
     "says": [
      "6 m/s",
      "from ahead"
     ],
     "value": 6,
     "from": 8
    },
    "post": {
     "says": [
      "Hollin",
      "21 m",
      "2 min early"
     ],
     "bearing": 20,
     "margin": 2
    },
    "mast": {
     "says": [
      "Hollin",
      "21 m"
     ]
    },
    "throw-line": {
     "says": "Throw the line",
     "state": "busy",
     "progress": 0.6
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "mooring.moored",
   "scenario": "mooring",
   "step": "moored",
   "about": "Hold it to the end",
   "light": "noon on snow",
   "frame": "frames/noon.webp",
   "state": {
    "height": 1840,
    "gas": 78,
    "sacks": 7,
    "speed": 2,
    "mast": 21,
    "town": "Hollin",
    "due": 2,
    "bearing": 20,
    "wind": {
     "from": 8,
     "strength": 6
    },
    "hold": {
     "use": 0.5
    },
    "throwing": 0.6
   },
   "steps": [
    {
     "step": "too-fast",
     "do": "Come within 40 m of the mast at 5 m/s",
     "state": {
      "height": 1840,
      "gas": 78,
      "sacks": 7,
      "speed": 5,
      "mast": 34,
      "town": "Hollin",
      "due": 2,
      "bearing": 20,
      "wind": {
       "from": 8,
       "strength": 6
      },
      "hold": {
       "use": 1
      }
     }
    },
    {
     "step": "slow-enough",
     "do": "Slow to 2 m/s",
     "state": {
      "speed": 2,
      "mast": 21
     }
    },
    {
     "step": "throwing",
     "do": "Hold the key for 0.6 s",
     "state": {
      "throwing": 0.6
     }
    },
    {
     "step": "moored",
     "do": "Hold it to the end",
     "state": {
      "hold": {
       "use": 0.5
      }
     }
    }
   ],
   "world": {
    "mast": [
     0.655,
     0.61
    ]
   },
   "shows": {
    "height": {
     "says": "1,840 m",
     "value": 1840
    },
    "gas": {
     "says": [
      "78 %",
      "steady"
     ],
     "value": 78,
     "trend": "steady"
    },
    "ballast": {
     "says": "7 of 8",
     "value": 7
    },
    "speed": {
     "says": "0 m/s",
     "value": 0
    },
    "wind": {
     "says": [
      "6 m/s",
      "from ahead"
     ],
     "value": 6,
     "from": 8
    },
    "post": {
     "says": [
      "Hollin",
      "moored",
      "2 min early"
     ],
     "bearing": 20,
     "margin": 2
    },
    "news": {
     "says": [
      "Moored at Hollin",
      "12 letters handed over"
     ]
    }
   },
   "happens": [
    "moored",
    "letters handed over"
   ],
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "torn.torn",
   "scenario": "torn",
   "step": "torn",
   "about": "Fly into the squall until the cloth goes",
   "light": "storm at night",
   "frame": "frames/storm.webp",
   "state": {
    "height": 1310,
    "climb": -6,
    "gas": 61,
    "sacks": 3,
    "speed": 11,
    "torn": true,
    "canvas": 1,
    "mast": 9400,
    "town": "Saint Brae",
    "due": 8,
    "bearing": -30,
    "wind": {
     "from": 160,
     "strength": 17
    }
   },
   "steps": [
    {
     "step": "torn",
     "do": "Fly into the squall until the cloth goes",
     "state": {
      "height": 1310,
      "climb": -6,
      "gas": 61,
      "sacks": 3,
      "speed": 11,
      "torn": true,
      "canvas": 1,
      "mast": 9400,
      "town": "Saint Brae",
      "due": 8,
      "bearing": -30,
      "wind": {
       "from": 160,
       "strength": 17
      }
     }
    }
   ],
   "world": {},
   "shows": {
    "height": {
     "says": "1,310 m",
     "value": 1310
    },
    "gas": {
     "says": [
      "61 %",
      "falling"
     ],
     "value": 61,
     "trend": "falling",
     "state": "danger"
    },
    "ballast": {
     "says": "3 of 8",
     "value": 3
    },
    "speed": {
     "says": "11 m/s",
     "value": 11
    },
    "wind": {
     "says": [
      "17 m/s",
      "from behind"
     ],
     "value": 17,
     "from": 160
    },
    "post": {
     "says": [
      "Saint Brae",
      "9.4 km",
      "6 min late"
     ],
     "bearing": -30,
     "margin": -6
    },
    "tear": {
     "says": [
      "Envelope torn",
      "gas for 3 min"
     ],
     "state": "danger"
    },
    "sinking": {
     "says": [
      "Cloud in 68 s"
     ],
     "state": "danger"
    },
    "patch": {
     "says": "Patch the tear"
    },
    "drop-ballast": {
     "says": "Drop a sack"
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "torn.patching",
   "scenario": "torn",
   "step": "patching",
   "about": "Hold the patch key for 2 s",
   "light": "storm at night",
   "frame": "frames/storm.webp",
   "state": {
    "height": 1310,
    "climb": -6,
    "gas": 61,
    "sacks": 3,
    "speed": 11,
    "torn": true,
    "canvas": 1,
    "mast": 9400,
    "town": "Saint Brae",
    "due": 8,
    "bearing": -30,
    "wind": {
     "from": 160,
     "strength": 17
    },
    "patching": 0.5
   },
   "steps": [
    {
     "step": "torn",
     "do": "Fly into the squall until the cloth goes",
     "state": {
      "height": 1310,
      "climb": -6,
      "gas": 61,
      "sacks": 3,
      "speed": 11,
      "torn": true,
      "canvas": 1,
      "mast": 9400,
      "town": "Saint Brae",
      "due": 8,
      "bearing": -30,
      "wind": {
       "from": 160,
       "strength": 17
      }
     }
    },
    {
     "step": "patching",
     "do": "Hold the patch key for 2 s",
     "state": {
      "patching": 0.5
     }
    }
   ],
   "world": {},
   "shows": {
    "height": {
     "says": "1,310 m",
     "value": 1310
    },
    "gas": {
     "says": [
      "61 %",
      "falling"
     ],
     "value": 61,
     "trend": "falling",
     "state": "danger"
    },
    "ballast": {
     "says": "3 of 8",
     "value": 3
    },
    "speed": {
     "says": "11 m/s",
     "value": 11
    },
    "wind": {
     "says": [
      "17 m/s",
      "from behind"
     ],
     "value": 17,
     "from": 160
    },
    "post": {
     "says": [
      "Saint Brae",
      "9.4 km",
      "6 min late"
     ],
     "bearing": -30,
     "margin": -6
    },
    "tear": {
     "says": [
      "Envelope torn",
      "gas for 3 min"
     ],
     "state": "danger"
    },
    "sinking": {
     "says": [
      "Cloud in 68 s"
     ],
     "state": "danger"
    },
    "patch": {
     "says": "Patch the tear",
     "state": "busy",
     "progress": 0.5
    },
    "drop-ballast": {
     "says": "Drop a sack"
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "torn.no-sacks",
   "scenario": "torn",
   "step": "no-sacks",
   "about": "Drop the last three sacks and keep sinking",
   "light": "storm at night",
   "frame": "frames/storm.webp",
   "state": {
    "height": 1120,
    "climb": -5,
    "gas": 48,
    "sacks": 0,
    "speed": 11,
    "torn": true,
    "canvas": 0,
    "mast": 9400,
    "town": "Saint Brae",
    "due": 8,
    "bearing": -30,
    "wind": {
     "from": 160,
     "strength": 17
    },
    "patching": 0
   },
   "steps": [
    {
     "step": "torn",
     "do": "Fly into the squall until the cloth goes",
     "state": {
      "height": 1310,
      "climb": -6,
      "gas": 61,
      "sacks": 3,
      "speed": 11,
      "torn": true,
      "canvas": 1,
      "mast": 9400,
      "town": "Saint Brae",
      "due": 8,
      "bearing": -30,
      "wind": {
       "from": 160,
       "strength": 17
      }
     }
    },
    {
     "step": "patching",
     "do": "Hold the patch key for 2 s",
     "state": {
      "patching": 0.5
     }
    },
    {
     "step": "no-sacks",
     "do": "Drop the last three sacks and keep sinking",
     "state": {
      "patching": 0,
      "sacks": 0,
      "canvas": 0,
      "height": 1120,
      "gas": 48,
      "climb": -5
     }
    }
   ],
   "world": {},
   "shows": {
    "height": {
     "says": "1,120 m",
     "value": 1120
    },
    "gas": {
     "says": [
      "48 %",
      "falling"
     ],
     "value": 48,
     "trend": "falling",
     "state": "danger"
    },
    "ballast": {
     "says": "0 of 8",
     "value": 0,
     "state": "empty"
    },
    "speed": {
     "says": "11 m/s",
     "value": 11
    },
    "wind": {
     "says": [
      "17 m/s",
      "from behind"
     ],
     "value": 17,
     "from": 160
    },
    "post": {
     "says": [
      "Saint Brae",
      "9.4 km",
      "6 min late"
     ],
     "bearing": -30,
     "margin": -6
    },
    "tear": {
     "says": [
      "Envelope torn",
      "gas for 1 min"
     ],
     "state": "danger"
    },
    "sinking": {
     "says": [
      "Cloud in 44 s"
     ],
     "state": "danger"
    },
    "patch": {
     "says": "Patch the tear",
     "blocked": "no-canvas"
    },
    "drop-ballast": {
     "says": "Drop a sack",
     "blocked": "none-left"
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "torn.patched",
   "scenario": "torn",
   "step": "patched",
   "about": "Patch the tear in time instead",
   "light": "storm at night",
   "frame": "frames/storm.webp",
   "state": {
    "height": 1180,
    "climb": 0,
    "gas": 54,
    "sacks": 2,
    "speed": 11,
    "torn": true,
    "canvas": 1,
    "mast": 9400,
    "town": "Saint Brae",
    "due": 8,
    "bearing": -30,
    "wind": {
     "from": 160,
     "strength": 17
    },
    "patching": 0.5,
    "hold": {
     "patch": 2
    }
   },
   "steps": [
    {
     "step": "torn",
     "do": "Fly into the squall until the cloth goes",
     "state": {
      "height": 1310,
      "climb": -6,
      "gas": 61,
      "sacks": 3,
      "speed": 11,
      "torn": true,
      "canvas": 1,
      "mast": 9400,
      "town": "Saint Brae",
      "due": 8,
      "bearing": -30,
      "wind": {
       "from": 160,
       "strength": 17
      }
     }
    },
    {
     "step": "patching",
     "do": "Hold the patch key for 2 s",
     "state": {
      "patching": 0.5
     }
    },
    {
     "step": "no-sacks",
     "do": "Drop the last three sacks and keep sinking",
     "state": {
      "patching": 0,
      "sacks": 0,
      "canvas": 0,
      "height": 1120,
      "gas": 48,
      "climb": -5
     }
    },
    {
     "step": "patched",
     "do": "Patch the tear in time instead",
     "state": {
      "sacks": 2,
      "canvas": 1,
      "height": 1180,
      "gas": 54,
      "climb": 0,
      "patching": 0.5,
      "hold": {
       "patch": 2
      }
     }
    }
   ],
   "world": {},
   "shows": {
    "height": {
     "says": "1,180 m",
     "value": 1180
    },
    "gas": {
     "says": [
      "54 %",
      "steady"
     ],
     "value": 54,
     "trend": "steady"
    },
    "ballast": {
     "says": "2 of 8",
     "value": 2
    },
    "speed": {
     "says": "11 m/s",
     "value": 11
    },
    "wind": {
     "says": [
      "17 m/s",
      "from behind"
     ],
     "value": 17,
     "from": 160
    },
    "post": {
     "says": [
      "Saint Brae",
      "9.4 km",
      "6 min late"
     ],
     "bearing": -30,
     "margin": -6
    },
    "news": {
     "says": "The patch holds"
    }
   },
   "happens": [
    "tear patched"
   ],
   "frame_size": [
    2560,
    1080
   ]
  }
 ],
 "settings": {
  "gamepad": {
   "keys": {
    "use": "A",
    "ballast": "X",
    "patch": "Y",
    "chart": "Menu",
    "back": "B",
    "choose": "◄ ►"
   },
   "scale": 1.0,
   "longer": 1.0,
   "words": {},
   "elements": {
    "height": {
     "kind": "reading",
     "question": "Am I above the cloud and below the ceiling?",
     "says": "Height in metres, on a scale that also shows the cloud top and the ceiling",
     "source": "game/ship.js:height",
     "appears": "always",
     "hidden": "The height of peaks the pilot hasn't seen",
     "missed": "The ship sinks into cloud and ice"
    },
    "gas": {
     "kind": "reading",
     "question": "How long can I stay up?",
     "says": "Lifting gas left in percent, and whether it is steady or falling",
     "source": "game/ship.js:gasTrend",
     "appears": "always",
     "hidden": "Where the envelope is torn",
     "missed": "The ship comes down"
    },
    "ballast": {
     "kind": "reading",
     "question": "How much weight can I still throw away?",
     "says": "Sacks left, out of eight",
     "source": "game/ship.js:sacks",
     "appears": "always",
     "missed": "Nothing is left to drop when it matters"
    },
    "speed": {
     "kind": "reading",
     "question": "Can I still stop in time?",
     "says": "Speed over the ground in metres a second",
     "source": "game/ship.js:speed",
     "appears": "always",
     "missed": "The ship runs past the mast"
    },
    "wind": {
     "kind": "reading",
     "question": "Which way will I be pushed?",
     "says": "Strength, and the side it comes from as the pilot faces",
     "source": "game/ship.js:wind",
     "appears": "always",
     "missed": "The ship drifts off course"
    },
    "post": {
     "kind": "reading",
     "question": "Where do I have to be, and when?",
     "says": "The next town, how far it is, and minutes early or late, or that no letters are for it",
     "source": "game/ship.js:margin",
     "appears": "always",
     "missed": "Letters arrive late"
    },
    "tear": {
     "kind": "warning",
     "says": "The envelope is torn, and how long the gas will last",
     "source": "game/ship.js:gasLeft",
     "appears": "the envelope is torn",
     "leaves": "the patch holds",
     "missed": "The ship is lost within minutes"
    },
    "sinking": {
     "kind": "warning",
     "says": "Time until the ship is in the cloud",
     "source": "game/ship.js:cloudIn",
     "appears": "the ship sinks faster than half a metre a second above the cloud",
     "leaves": "it stops sinking",
     "missed": "Ice, and no view"
    },
    "patch": {
     "kind": "action",
     "verb": "Patch the tear",
     "input": "patch",
     "gesture": "hold 4 s",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:patch",
     "appears": "the envelope is torn",
     "blocked": {
      "no-canvas": {
       "when": "no canvas is left",
       "says": "No canvas left"
      }
     },
     "results": {
      "done": "the gas stops falling and one canvas is used",
      "cancelled": "let go early and nothing is used"
     }
    },
    "drop-ballast": {
     "kind": "action",
     "verb": "Drop a sack",
     "input": "ballast",
     "gesture": "press",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:dropBallast",
     "appears": "the ship is sinking toward the cloud",
     "blocked": {
      "none-left": {
       "when": "all eight sacks are gone",
       "says": "No sacks left"
      }
     },
     "results": {
      "done": "one sack is gone and the ship rises"
     }
    },
    "throw-line": {
     "kind": "action",
     "verb": "Throw the line",
     "input": "use",
     "gesture": "hold 1 s",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:throwLine",
     "appears": "the mast is within 40 m and the ship isn't moored",
     "blocked": {
      "too-fast": {
       "when": "faster than 3 m/s",
       "says": "Too fast. Slow to 3 m/s"
      }
     },
     "results": {
      "done": "the ship is moored",
      "cancelled": "let go early and the line stays aboard"
     }
    },
    "mast": {
     "kind": "marker",
     "says": "The town's name and the distance to its mast",
     "source": "game/ship.js:mast",
     "appears": "the mast is in view and the ship isn't moored"
    },
    "news": {
     "kind": "notice",
     "says": "What was just done, and the letters handed over",
     "source": "game/ship.js:notice",
     "appears": "a landing or a repair has succeeded",
     "leaves": "after 5 seconds"
    }
   },
   "shows": {
    "cruise.steady": {
     "height": {
      "says": "1,240 m",
      "value": 1240
     },
     "gas": {
      "says": [
       "86 %",
       "steady"
      ],
      "value": 86,
      "trend": "steady"
     },
     "ballast": {
      "says": "8 of 8",
      "value": 8
     },
     "speed": {
      "says": "9 m/s",
      "value": 9
     },
     "wind": {
      "says": [
       "4 m/s",
       "from the left"
      ],
      "value": 4,
      "from": 300
     },
     "post": {
      "says": [
       "Hollin",
       "6.2 km",
       "3 min early"
      ],
      "bearing": 12,
      "margin": 3
     },
     "mast": {
      "says": [
       "Hollin",
       "6.2 km"
      ]
     }
    },
    "cruise.no-letters": {
     "height": {
      "says": "1,240 m",
      "value": 1240
     },
     "gas": {
      "says": [
       "86 %",
       "steady"
      ],
      "value": 86,
      "trend": "steady"
     },
     "ballast": {
      "says": "8 of 8",
      "value": 8
     },
     "speed": {
      "says": "9 m/s",
      "value": 9
     },
     "wind": {
      "says": [
       "4 m/s",
       "from the left"
      ],
      "value": 4,
      "from": 300
     },
     "post": {
      "says": [
       "Ostrel",
       "34.0 km",
       "no letters"
      ],
      "bearing": -52,
      "margin": null
     },
     "mast": {
      "says": [
       "Ostrel",
       "34.0 km"
      ]
     }
    },
    "mooring.too-fast": {
     "height": {
      "says": "1,840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "steady"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 of 8",
      "value": 7
     },
     "speed": {
      "says": "5 m/s",
      "value": 5
     },
     "wind": {
      "says": [
       "6 m/s",
       "from ahead"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "34 m",
       "2 min early"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "34 m"
      ]
     },
     "throw-line": {
      "says": "Throw the line",
      "blocked": "too-fast"
     }
    },
    "mooring.slow-enough": {
     "height": {
      "says": "1,840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "steady"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 of 8",
      "value": 7
     },
     "speed": {
      "says": "2 m/s",
      "value": 2
     },
     "wind": {
      "says": [
       "6 m/s",
       "from ahead"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "21 m",
       "2 min early"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "21 m"
      ]
     },
     "throw-line": {
      "says": "Throw the line"
     }
    },
    "mooring.throwing": {
     "height": {
      "says": "1,840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "steady"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 of 8",
      "value": 7
     },
     "speed": {
      "says": "2 m/s",
      "value": 2
     },
     "wind": {
      "says": [
       "6 m/s",
       "from ahead"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "21 m",
       "2 min early"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "21 m"
      ]
     },
     "throw-line": {
      "says": "Throw the line",
      "state": "busy",
      "progress": 0.6
     }
    },
    "mooring.moored": {
     "height": {
      "says": "1,840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "steady"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 of 8",
      "value": 7
     },
     "speed": {
      "says": "0 m/s",
      "value": 0
     },
     "wind": {
      "says": [
       "6 m/s",
       "from ahead"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "moored",
       "2 min early"
      ],
      "bearing": 20,
      "margin": 2
     },
     "news": {
      "says": [
       "Moored at Hollin",
       "12 letters handed over"
      ]
     }
    },
    "torn.torn": {
     "height": {
      "says": "1,310 m",
      "value": 1310
     },
     "gas": {
      "says": [
       "61 %",
       "falling"
      ],
      "value": 61,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "3 of 8",
      "value": 3
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "from behind"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9.4 km",
       "6 min late"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Envelope torn",
       "gas for 3 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Cloud in 68 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Patch the tear"
     },
     "drop-ballast": {
      "says": "Drop a sack"
     }
    },
    "torn.patching": {
     "height": {
      "says": "1,310 m",
      "value": 1310
     },
     "gas": {
      "says": [
       "61 %",
       "falling"
      ],
      "value": 61,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "3 of 8",
      "value": 3
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "from behind"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9.4 km",
       "6 min late"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Envelope torn",
       "gas for 3 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Cloud in 68 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Patch the tear",
      "state": "busy",
      "progress": 0.5
     },
     "drop-ballast": {
      "says": "Drop a sack"
     }
    },
    "torn.no-sacks": {
     "height": {
      "says": "1,120 m",
      "value": 1120
     },
     "gas": {
      "says": [
       "48 %",
       "falling"
      ],
      "value": 48,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "0 of 8",
      "value": 0,
      "state": "empty"
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "from behind"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9.4 km",
       "6 min late"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Envelope torn",
       "gas for 1 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Cloud in 44 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Patch the tear",
      "blocked": "no-canvas"
     },
     "drop-ballast": {
      "says": "Drop a sack",
      "blocked": "none-left"
     }
    },
    "torn.patched": {
     "height": {
      "says": "1,180 m",
      "value": 1180
     },
     "gas": {
      "says": [
       "54 %",
       "steady"
      ],
      "value": 54,
      "trend": "steady"
     },
     "ballast": {
      "says": "2 of 8",
      "value": 2
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "from behind"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9.4 km",
       "6 min late"
      ],
      "bearing": -30,
      "margin": -6
     },
     "news": {
      "says": "The patch holds"
     }
    }
   }
  },
  "large": {
   "keys": {},
   "scale": 1.2,
   "longer": 1.0,
   "words": {},
   "elements": {
    "height": {
     "kind": "reading",
     "question": "Am I above the cloud and below the ceiling?",
     "says": "Height in metres, on a scale that also shows the cloud top and the ceiling",
     "source": "game/ship.js:height",
     "appears": "always",
     "hidden": "The height of peaks the pilot hasn't seen",
     "missed": "The ship sinks into cloud and ice"
    },
    "gas": {
     "kind": "reading",
     "question": "How long can I stay up?",
     "says": "Lifting gas left in percent, and whether it is steady or falling",
     "source": "game/ship.js:gasTrend",
     "appears": "always",
     "hidden": "Where the envelope is torn",
     "missed": "The ship comes down"
    },
    "ballast": {
     "kind": "reading",
     "question": "How much weight can I still throw away?",
     "says": "Sacks left, out of eight",
     "source": "game/ship.js:sacks",
     "appears": "always",
     "missed": "Nothing is left to drop when it matters"
    },
    "speed": {
     "kind": "reading",
     "question": "Can I still stop in time?",
     "says": "Speed over the ground in metres a second",
     "source": "game/ship.js:speed",
     "appears": "always",
     "missed": "The ship runs past the mast"
    },
    "wind": {
     "kind": "reading",
     "question": "Which way will I be pushed?",
     "says": "Strength, and the side it comes from as the pilot faces",
     "source": "game/ship.js:wind",
     "appears": "always",
     "missed": "The ship drifts off course"
    },
    "post": {
     "kind": "reading",
     "question": "Where do I have to be, and when?",
     "says": "The next town, how far it is, and minutes early or late, or that no letters are for it",
     "source": "game/ship.js:margin",
     "appears": "always",
     "missed": "Letters arrive late"
    },
    "tear": {
     "kind": "warning",
     "says": "The envelope is torn, and how long the gas will last",
     "source": "game/ship.js:gasLeft",
     "appears": "the envelope is torn",
     "leaves": "the patch holds",
     "missed": "The ship is lost within minutes"
    },
    "sinking": {
     "kind": "warning",
     "says": "Time until the ship is in the cloud",
     "source": "game/ship.js:cloudIn",
     "appears": "the ship sinks faster than half a metre a second above the cloud",
     "leaves": "it stops sinking",
     "missed": "Ice, and no view"
    },
    "patch": {
     "kind": "action",
     "verb": "Patch the tear",
     "input": "patch",
     "gesture": "hold 4 s",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:patch",
     "appears": "the envelope is torn",
     "blocked": {
      "no-canvas": {
       "when": "no canvas is left",
       "says": "No canvas left"
      }
     },
     "results": {
      "done": "the gas stops falling and one canvas is used",
      "cancelled": "let go early and nothing is used"
     }
    },
    "drop-ballast": {
     "kind": "action",
     "verb": "Drop a sack",
     "input": "ballast",
     "gesture": "press",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:dropBallast",
     "appears": "the ship is sinking toward the cloud",
     "blocked": {
      "none-left": {
       "when": "all eight sacks are gone",
       "says": "No sacks left"
      }
     },
     "results": {
      "done": "one sack is gone and the ship rises"
     }
    },
    "throw-line": {
     "kind": "action",
     "verb": "Throw the line",
     "input": "use",
     "gesture": "hold 1 s",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:throwLine",
     "appears": "the mast is within 40 m and the ship isn't moored",
     "blocked": {
      "too-fast": {
       "when": "faster than 3 m/s",
       "says": "Too fast. Slow to 3 m/s"
      }
     },
     "results": {
      "done": "the ship is moored",
      "cancelled": "let go early and the line stays aboard"
     }
    },
    "mast": {
     "kind": "marker",
     "says": "The town's name and the distance to its mast",
     "source": "game/ship.js:mast",
     "appears": "the mast is in view and the ship isn't moored"
    },
    "news": {
     "kind": "notice",
     "says": "What was just done, and the letters handed over",
     "source": "game/ship.js:notice",
     "appears": "a landing or a repair has succeeded",
     "leaves": "after 5 seconds"
    }
   },
   "shows": {
    "cruise.steady": {
     "height": {
      "says": "1,240 m",
      "value": 1240
     },
     "gas": {
      "says": [
       "86 %",
       "steady"
      ],
      "value": 86,
      "trend": "steady"
     },
     "ballast": {
      "says": "8 of 8",
      "value": 8
     },
     "speed": {
      "says": "9 m/s",
      "value": 9
     },
     "wind": {
      "says": [
       "4 m/s",
       "from the left"
      ],
      "value": 4,
      "from": 300
     },
     "post": {
      "says": [
       "Hollin",
       "6.2 km",
       "3 min early"
      ],
      "bearing": 12,
      "margin": 3
     },
     "mast": {
      "says": [
       "Hollin",
       "6.2 km"
      ]
     }
    },
    "cruise.no-letters": {
     "height": {
      "says": "1,240 m",
      "value": 1240
     },
     "gas": {
      "says": [
       "86 %",
       "steady"
      ],
      "value": 86,
      "trend": "steady"
     },
     "ballast": {
      "says": "8 of 8",
      "value": 8
     },
     "speed": {
      "says": "9 m/s",
      "value": 9
     },
     "wind": {
      "says": [
       "4 m/s",
       "from the left"
      ],
      "value": 4,
      "from": 300
     },
     "post": {
      "says": [
       "Ostrel",
       "34.0 km",
       "no letters"
      ],
      "bearing": -52,
      "margin": null
     },
     "mast": {
      "says": [
       "Ostrel",
       "34.0 km"
      ]
     }
    },
    "mooring.too-fast": {
     "height": {
      "says": "1,840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "steady"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 of 8",
      "value": 7
     },
     "speed": {
      "says": "5 m/s",
      "value": 5
     },
     "wind": {
      "says": [
       "6 m/s",
       "from ahead"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "34 m",
       "2 min early"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "34 m"
      ]
     },
     "throw-line": {
      "says": "Throw the line",
      "blocked": "too-fast"
     }
    },
    "mooring.slow-enough": {
     "height": {
      "says": "1,840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "steady"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 of 8",
      "value": 7
     },
     "speed": {
      "says": "2 m/s",
      "value": 2
     },
     "wind": {
      "says": [
       "6 m/s",
       "from ahead"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "21 m",
       "2 min early"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "21 m"
      ]
     },
     "throw-line": {
      "says": "Throw the line"
     }
    },
    "mooring.throwing": {
     "height": {
      "says": "1,840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "steady"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 of 8",
      "value": 7
     },
     "speed": {
      "says": "2 m/s",
      "value": 2
     },
     "wind": {
      "says": [
       "6 m/s",
       "from ahead"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "21 m",
       "2 min early"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "21 m"
      ]
     },
     "throw-line": {
      "says": "Throw the line",
      "state": "busy",
      "progress": 0.6
     }
    },
    "mooring.moored": {
     "height": {
      "says": "1,840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "steady"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 of 8",
      "value": 7
     },
     "speed": {
      "says": "0 m/s",
      "value": 0
     },
     "wind": {
      "says": [
       "6 m/s",
       "from ahead"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "moored",
       "2 min early"
      ],
      "bearing": 20,
      "margin": 2
     },
     "news": {
      "says": [
       "Moored at Hollin",
       "12 letters handed over"
      ]
     }
    },
    "torn.torn": {
     "height": {
      "says": "1,310 m",
      "value": 1310
     },
     "gas": {
      "says": [
       "61 %",
       "falling"
      ],
      "value": 61,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "3 of 8",
      "value": 3
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "from behind"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9.4 km",
       "6 min late"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Envelope torn",
       "gas for 3 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Cloud in 68 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Patch the tear"
     },
     "drop-ballast": {
      "says": "Drop a sack"
     }
    },
    "torn.patching": {
     "height": {
      "says": "1,310 m",
      "value": 1310
     },
     "gas": {
      "says": [
       "61 %",
       "falling"
      ],
      "value": 61,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "3 of 8",
      "value": 3
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "from behind"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9.4 km",
       "6 min late"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Envelope torn",
       "gas for 3 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Cloud in 68 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Patch the tear",
      "state": "busy",
      "progress": 0.5
     },
     "drop-ballast": {
      "says": "Drop a sack"
     }
    },
    "torn.no-sacks": {
     "height": {
      "says": "1,120 m",
      "value": 1120
     },
     "gas": {
      "says": [
       "48 %",
       "falling"
      ],
      "value": 48,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "0 of 8",
      "value": 0,
      "state": "empty"
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "from behind"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9.4 km",
       "6 min late"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Envelope torn",
       "gas for 1 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Cloud in 44 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Patch the tear",
      "blocked": "no-canvas"
     },
     "drop-ballast": {
      "says": "Drop a sack",
      "blocked": "none-left"
     }
    },
    "torn.patched": {
     "height": {
      "says": "1,180 m",
      "value": 1180
     },
     "gas": {
      "says": [
       "54 %",
       "steady"
      ],
      "value": 54,
      "trend": "steady"
     },
     "ballast": {
      "says": "2 of 8",
      "value": 2
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "from behind"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9.4 km",
       "6 min late"
      ],
      "bearing": -30,
      "margin": -6
     },
     "news": {
      "says": "The patch holds"
     }
    }
   }
  },
  "german": {
   "keys": {},
   "scale": 1.0,
   "longer": 1.0,
   "words": {
    "1,234.5": "1.234,5",
    "steady": "stabil",
    "falling": "fällt",
    "{} of 8": "{} von 8",
    "of 8": "von 8",
    "over ground": "über Grund",
    "from ahead": "von vorn",
    "from the right": "von rechts",
    "from behind": "von hinten",
    "from the left": "von links",
    "Hollin": "Hollin",
    "Carrow": "Carrow",
    "Saint Brae": "Saint Brae",
    "Ostrel": "Ostrel",
    "{} min early": "{} min voraus",
    "{} min late": "{} min Verzug",
    "on time": "pünktlich",
    "no letters": "keine Briefe",
    "moored": "vertäut",
    "Envelope torn": "Hülle gerissen",
    "gas for {} min": "Gas für {} min",
    "gas for {} s": "Gas für {} s",
    "Cloud in {} s": "Wolken in {} s",
    "Patch the tear": "Riss flicken",
    "hold 4 s": "4 s halten",
    "No canvas left": "Kein Segeltuch mehr",
    "Drop a sack": "Sack abwerfen",
    "press": "drücken",
    "No sacks left": "Keine Säcke mehr",
    "Throw the line": "Leine werfen",
    "hold 1 s": "1 s halten",
    "Too fast. Slow to 3 m/s": "Zu schnell, max. 3 m/s",
    "Moored at {}": "Vertäut in {}",
    "{} letters handed over": "{} Briefe übergeben",
    "The patch holds": "Der Flicken hält",
    "Wind": "Wind",
    "Speed": "Tempo",
    "Gas": "Gas",
    "Ballast": "Ballast",
    "Sack": "Sack",
    "{} letters": "{} Briefe",
    "The sack is empty": "Der Sack ist leer",
    "Ask at a town": "Frag in einem Ort nach",
    "Distance": "Strecke",
    "Flight": "Flugzeit",
    "Arrive": "Ankunft",
    "Needs": "Braucht",
    "gas sold here": "hier gibt es Gas",
    "no gas here": "hier kein Gas",
    "Set course": "Kurs setzen",
    "Not enough gas": "Nicht genug Gas",
    "Choose a town": "Ort wählen",
    "Back to the ship": "Zurück zum Schiff",
    "press, or point": "drücken oder zeigen",
    "Telegram": "Telegramm",
    "a forecast": "Vorhersage",
    "Storm from the west": "Sturm aus Westen",
    "about {}": "gegen {}",
    "as far as the gas reaches": "so weit reicht das Gas",
    "{} min": "{} min"
   },
   "elements": {
    "height": {
     "kind": "reading",
     "question": "Am I above the cloud and below the ceiling?",
     "says": "Height in metres, on a scale that also shows the cloud top and the ceiling",
     "source": "game/ship.js:height",
     "appears": "always",
     "hidden": "The height of peaks the pilot hasn't seen",
     "missed": "The ship sinks into cloud and ice"
    },
    "gas": {
     "kind": "reading",
     "question": "How long can I stay up?",
     "says": "Lifting gas left in percent, and whether it is steady or falling",
     "source": "game/ship.js:gasTrend",
     "appears": "always",
     "hidden": "Where the envelope is torn",
     "missed": "The ship comes down"
    },
    "ballast": {
     "kind": "reading",
     "question": "How much weight can I still throw away?",
     "says": "Sacks left, out of eight",
     "source": "game/ship.js:sacks",
     "appears": "always",
     "missed": "Nothing is left to drop when it matters"
    },
    "speed": {
     "kind": "reading",
     "question": "Can I still stop in time?",
     "says": "Speed over the ground in metres a second",
     "source": "game/ship.js:speed",
     "appears": "always",
     "missed": "The ship runs past the mast"
    },
    "wind": {
     "kind": "reading",
     "question": "Which way will I be pushed?",
     "says": "Strength, and the side it comes from as the pilot faces",
     "source": "game/ship.js:wind",
     "appears": "always",
     "missed": "The ship drifts off course"
    },
    "post": {
     "kind": "reading",
     "question": "Where do I have to be, and when?",
     "says": "The next town, how far it is, and minutes early or late, or that no letters are for it",
     "source": "game/ship.js:margin",
     "appears": "always",
     "missed": "Letters arrive late"
    },
    "tear": {
     "kind": "warning",
     "says": "The envelope is torn, and how long the gas will last",
     "source": "game/ship.js:gasLeft",
     "appears": "the envelope is torn",
     "leaves": "the patch holds",
     "missed": "The ship is lost within minutes"
    },
    "sinking": {
     "kind": "warning",
     "says": "Time until the ship is in the cloud",
     "source": "game/ship.js:cloudIn",
     "appears": "the ship sinks faster than half a metre a second above the cloud",
     "leaves": "it stops sinking",
     "missed": "Ice, and no view"
    },
    "patch": {
     "kind": "action",
     "verb": "Riss flicken",
     "input": "patch",
     "gesture": "4 s halten",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:patch",
     "appears": "the envelope is torn",
     "blocked": {
      "no-canvas": {
       "when": "no canvas is left",
       "says": "Kein Segeltuch mehr"
      }
     },
     "results": {
      "done": "the gas stops falling and one canvas is used",
      "cancelled": "let go early and nothing is used"
     }
    },
    "drop-ballast": {
     "kind": "action",
     "verb": "Sack abwerfen",
     "input": "ballast",
     "gesture": "drücken",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:dropBallast",
     "appears": "the ship is sinking toward the cloud",
     "blocked": {
      "none-left": {
       "when": "all eight sacks are gone",
       "says": "Keine Säcke mehr"
      }
     },
     "results": {
      "done": "one sack is gone and the ship rises"
     }
    },
    "throw-line": {
     "kind": "action",
     "verb": "Leine werfen",
     "input": "use",
     "gesture": "1 s halten",
     "source": "game/ship.js:offers",
     "command": "game/ship.js:throwLine",
     "appears": "the mast is within 40 m and the ship isn't moored",
     "blocked": {
      "too-fast": {
       "when": "faster than 3 m/s",
       "says": "Zu schnell, max. 3 m/s"
      }
     },
     "results": {
      "done": "the ship is moored",
      "cancelled": "let go early and the line stays aboard"
     }
    },
    "mast": {
     "kind": "marker",
     "says": "The town's name and the distance to its mast",
     "source": "game/ship.js:mast",
     "appears": "the mast is in view and the ship isn't moored"
    },
    "news": {
     "kind": "notice",
     "says": "What was just done, and the letters handed over",
     "source": "game/ship.js:notice",
     "appears": "a landing or a repair has succeeded",
     "leaves": "after 5 seconds"
    }
   },
   "shows": {
    "cruise.steady": {
     "height": {
      "says": "1.240 m",
      "value": 1240
     },
     "gas": {
      "says": [
       "86 %",
       "stabil"
      ],
      "value": 86,
      "trend": "steady"
     },
     "ballast": {
      "says": "8 von 8",
      "value": 8
     },
     "speed": {
      "says": "9 m/s",
      "value": 9
     },
     "wind": {
      "says": [
       "4 m/s",
       "von links"
      ],
      "value": 4,
      "from": 300
     },
     "post": {
      "says": [
       "Hollin",
       "6,2 km",
       "3 min voraus"
      ],
      "bearing": 12,
      "margin": 3
     },
     "mast": {
      "says": [
       "Hollin",
       "6,2 km"
      ]
     }
    },
    "cruise.no-letters": {
     "height": {
      "says": "1.240 m",
      "value": 1240
     },
     "gas": {
      "says": [
       "86 %",
       "stabil"
      ],
      "value": 86,
      "trend": "steady"
     },
     "ballast": {
      "says": "8 von 8",
      "value": 8
     },
     "speed": {
      "says": "9 m/s",
      "value": 9
     },
     "wind": {
      "says": [
       "4 m/s",
       "von links"
      ],
      "value": 4,
      "from": 300
     },
     "post": {
      "says": [
       "Ostrel",
       "34,0 km",
       "keine Briefe"
      ],
      "bearing": -52,
      "margin": null
     },
     "mast": {
      "says": [
       "Ostrel",
       "34,0 km"
      ]
     }
    },
    "mooring.too-fast": {
     "height": {
      "says": "1.840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "stabil"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 von 8",
      "value": 7
     },
     "speed": {
      "says": "5 m/s",
      "value": 5
     },
     "wind": {
      "says": [
       "6 m/s",
       "von vorn"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "34 m",
       "2 min voraus"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "34 m"
      ]
     },
     "throw-line": {
      "says": "Leine werfen",
      "blocked": "too-fast"
     }
    },
    "mooring.slow-enough": {
     "height": {
      "says": "1.840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "stabil"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 von 8",
      "value": 7
     },
     "speed": {
      "says": "2 m/s",
      "value": 2
     },
     "wind": {
      "says": [
       "6 m/s",
       "von vorn"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "21 m",
       "2 min voraus"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "21 m"
      ]
     },
     "throw-line": {
      "says": "Leine werfen"
     }
    },
    "mooring.throwing": {
     "height": {
      "says": "1.840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "stabil"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 von 8",
      "value": 7
     },
     "speed": {
      "says": "2 m/s",
      "value": 2
     },
     "wind": {
      "says": [
       "6 m/s",
       "von vorn"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "21 m",
       "2 min voraus"
      ],
      "bearing": 20,
      "margin": 2
     },
     "mast": {
      "says": [
       "Hollin",
       "21 m"
      ]
     },
     "throw-line": {
      "says": "Leine werfen",
      "state": "busy",
      "progress": 0.6
     }
    },
    "mooring.moored": {
     "height": {
      "says": "1.840 m",
      "value": 1840
     },
     "gas": {
      "says": [
       "78 %",
       "stabil"
      ],
      "value": 78,
      "trend": "steady"
     },
     "ballast": {
      "says": "7 von 8",
      "value": 7
     },
     "speed": {
      "says": "0 m/s",
      "value": 0
     },
     "wind": {
      "says": [
       "6 m/s",
       "von vorn"
      ],
      "value": 6,
      "from": 8
     },
     "post": {
      "says": [
       "Hollin",
       "vertäut",
       "2 min voraus"
      ],
      "bearing": 20,
      "margin": 2
     },
     "news": {
      "says": [
       "Vertäut in Hollin",
       "12 Briefe übergeben"
      ]
     }
    },
    "torn.torn": {
     "height": {
      "says": "1.310 m",
      "value": 1310
     },
     "gas": {
      "says": [
       "61 %",
       "fällt"
      ],
      "value": 61,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "3 von 8",
      "value": 3
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "von hinten"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9,4 km",
       "6 min Verzug"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Hülle gerissen",
       "Gas für 3 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Wolken in 68 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Riss flicken"
     },
     "drop-ballast": {
      "says": "Sack abwerfen"
     }
    },
    "torn.patching": {
     "height": {
      "says": "1.310 m",
      "value": 1310
     },
     "gas": {
      "says": [
       "61 %",
       "fällt"
      ],
      "value": 61,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "3 von 8",
      "value": 3
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "von hinten"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9,4 km",
       "6 min Verzug"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Hülle gerissen",
       "Gas für 3 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Wolken in 68 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Riss flicken",
      "state": "busy",
      "progress": 0.5
     },
     "drop-ballast": {
      "says": "Sack abwerfen"
     }
    },
    "torn.no-sacks": {
     "height": {
      "says": "1.120 m",
      "value": 1120
     },
     "gas": {
      "says": [
       "48 %",
       "fällt"
      ],
      "value": 48,
      "trend": "falling",
      "state": "danger"
     },
     "ballast": {
      "says": "0 von 8",
      "value": 0,
      "state": "empty"
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "von hinten"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9,4 km",
       "6 min Verzug"
      ],
      "bearing": -30,
      "margin": -6
     },
     "tear": {
      "says": [
       "Hülle gerissen",
       "Gas für 1 min"
      ],
      "state": "danger"
     },
     "sinking": {
      "says": [
       "Wolken in 44 s"
      ],
      "state": "danger"
     },
     "patch": {
      "says": "Riss flicken",
      "blocked": "no-canvas"
     },
     "drop-ballast": {
      "says": "Sack abwerfen",
      "blocked": "none-left"
     }
    },
    "torn.patched": {
     "height": {
      "says": "1.180 m",
      "value": 1180
     },
     "gas": {
      "says": [
       "54 %",
       "stabil"
      ],
      "value": 54,
      "trend": "steady"
     },
     "ballast": {
      "says": "2 von 8",
      "value": 2
     },
     "speed": {
      "says": "11 m/s",
      "value": 11
     },
     "wind": {
      "says": [
       "17 m/s",
       "von hinten"
      ],
      "value": 17,
      "from": 160
     },
     "post": {
      "says": [
       "Saint Brae",
       "9,4 km",
       "6 min Verzug"
      ],
      "bearing": -30,
      "margin": -6
     },
     "news": {
      "says": "Der Flicken hält"
     }
    }
   }
  }
 }
};
