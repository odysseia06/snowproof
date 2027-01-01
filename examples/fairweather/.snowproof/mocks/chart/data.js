// Written by snowproof.py from the design files. Change those instead.
window.SNOWPROOF = {
 "surface": "chart",
 "root": "../../../",
 "elements": {
  "map": {
   "kind": "picture",
   "question": "Where are the towns, and which way does the wind push?",
   "says": "The ship, the towns the pilot has heard of, the winds reported today, the course being weighed, and how far the gas aboard would reach",
   "source": "game/post.js:TOWNS",
   "appears": "always",
   "hidden": "Towns nobody has named yet, and peaks that have not been seen"
  },
  "sack": {
   "kind": "list",
   "question": "What do I owe, and what is most urgent?",
   "says": "Letters aboard by town and the time they are due, the most urgent first",
   "source": "game/post.js:sack",
   "appears": "always",
   "missed": "Letters arrive late"
  },
  "town": {
   "kind": "reading",
   "question": "Is this town worth the flight?",
   "says": "Distance, flying time, gas needed beside gas aboard, arrival against the due time, and whether gas can be had there",
   "source": "game/post.js:flight",
   "appears": "always"
  },
  "weather": {
   "kind": "reading",
   "question": "What will get in the way?",
   "says": "The newest report and what it expects, marked as a forecast",
   "source": "game/post.js:forecast",
   "appears": "a town has reported",
   "hidden": "Whether the forecast is right"
  },
  "choose": {
   "kind": "action",
   "verb": "Choose a town",
   "input": "choose",
   "gesture": "press, or point",
   "source": "game/post.js:TOWNS",
   "command": "game/post.js:choose",
   "appears": "always",
   "results": {
    "done": "the other town's figures and course are shown. Nothing else changes"
   }
  },
  "set-course": {
   "kind": "action",
   "verb": "Set course",
   "input": "use",
   "gesture": "press",
   "source": "game/post.js:refuses",
   "command": "game/post.js:setCourse",
   "appears": "a town other than the current course is chosen",
   "blocked": {
    "not-enough-gas": {
     "when": "the flight needs more than the gas aboard less a tenth",
     "says": "Not enough gas"
    }
   },
   "results": {
    "done": "the ship turns to the new town and the chart closes"
   }
  },
  "close": {
   "kind": "action",
   "verb": "Back to the ship",
   "input": "back",
   "gesture": "press",
   "source": "none yet",
   "appears": "always",
   "results": {
    "done": "the chart closes and the course stays as it was"
   }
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
   "surface": "chart",
   "base": [
    1920,
    1080
   ],
   "scale": "smallest",
   "safe": 40,
   "centred": "16:9",
   "regions": {
    "sheet": {
     "at": "centre",
     "size": [
      "fill",
      "fill"
     ],
     "align": "stretch",
     "holds": [
      "map"
     ],
     "over": true
    },
    "owed": {
     "at": "top-left",
     "offset": [
      44,
      44
     ],
     "size": [
      400,
      700
     ],
     "holds": [
      "sack"
     ]
    },
    "weighed": {
     "at": "top-right",
     "offset": [
      -44,
      44
     ],
     "size": [
      440,
      820
     ],
     "align": "stretch",
     "gap": 18,
     "holds": [
      "town",
      "set-course"
     ]
    },
    "report": {
     "at": "bottom-left",
     "offset": [
      44,
      -44
     ],
     "size": [
      480,
      164
     ],
     "holds": [
      "weather"
     ]
    },
    "keys": {
     "at": "bottom-right",
     "offset": [
      -44,
      -44
     ],
     "size": [
      640,
      64
     ],
     "flow": "row",
     "gap": 14,
     "holds": [
      "choose",
      "close"
     ]
    }
   },
   "focus": [
    "choose",
    "set-course",
    "close"
   ]
  }
 },
 "css": "/* Written by snowproof.py from ui/shared/tokens.yaml. Change the design, then run `tokens` again. */\n:root {\n  --paper: #f6eedd;\n  --paper-deep: #e9dcc0;\n  --manila: #e8c98f;\n  --ink: #16264a;\n  --ink-soft: #42527a;\n  --blue: #2257a5;\n  --red: #c32b21;\n  --red-deep: #8f1a14;\n  --refused: #5f6b84;\n  --type-place-font: Josefin Sans;\n  --type-place-weight: 700;\n  --type-place-size: 50px;\n  --type-place-spacing: 0.055;\n  --type-place-case: upper;\n  --type-title-font: Josefin Sans;\n  --type-title-weight: 700;\n  --type-title-size: 32px;\n  --type-title-spacing: 0.05;\n  --type-title-case: upper;\n  --type-label-font: Josefin Sans;\n  --type-label-weight: 700;\n  --type-label-size: 21px;\n  --type-label-spacing: 0.09;\n  --type-label-case: upper;\n  --type-figure-font: Cooper Hewitt;\n  --type-figure-weight: 800;\n  --type-figure-size: 54px;\n  --type-order-font: Cooper Hewitt;\n  --type-order-weight: 800;\n  --type-order-size: 32px;\n  --type-text-font: Cooper Hewitt;\n  --type-text-weight: 700;\n  --type-text-size: 24px;\n  --type-hand-font: Spectral;\n  --type-hand-weight: 600;\n  --type-hand-size: 25px;\n  --type-hand-style: italic;\n  --motion-stamp: 120ms;\n  --motion-cancel: 180ms;\n  --motion-alarm: 220ms;\n}\n",
 "moments": [
  {
   "name": "planning.reachable",
   "scenario": "planning",
   "step": "reachable",
   "about": "Open the chart with letters for three towns and choose Carrow",
   "light": "paper",
   "frame": "frames/morning.webp",
   "state": {
    "now": "13:20",
    "gas": 54,
    "letters": null,
    "forecast": true,
    "chosen": "carrow",
    "course": "hollin"
   },
   "steps": [
    {
     "step": "reachable",
     "do": "Open the chart with letters for three towns and choose Carrow",
     "state": {
      "now": "13:20",
      "gas": 54,
      "letters": null,
      "forecast": true,
      "chosen": "carrow",
      "course": "hollin"
     }
    }
   ],
   "world": {},
   "shows": {
    "map": {
     "says": [
      "Hollin",
      "Carrow",
      "Saint Brae",
      "Ostrel"
     ],
     "chosen": "carrow",
     "course": "hollin"
    },
    "sack": {
     "says": [
      "Hollin",
      "13:42",
      "Saint Brae",
      "13:55",
      "Carrow",
      "14:10",
      "27 letters"
     ],
     "rows": [
      {
       "town": "hollin",
       "name": "Hollin",
       "letters": 12,
       "due": "13:42",
       "left": "22 min"
      },
      {
       "town": "brae",
       "name": "Saint Brae",
       "letters": 6,
       "due": "13:55",
       "left": "35 min"
      },
      {
       "town": "carrow",
       "name": "Carrow",
       "letters": 9,
       "due": "14:10",
       "left": "50 min"
      }
     ]
    },
    "town": {
     "says": [
      "Carrow",
      "11 km",
      "24 min",
      "14 %",
      "54 %",
      "26 min early",
      "gas sold here"
     ],
     "need": 14,
     "have": 54,
     "late": false,
     "refill": true,
     "km": "11 km",
     "time": "24 min",
     "arrive": "26 min early"
    },
    "weather": {
     "says": [
      "Storm from the west",
      "about 15:00"
     ]
    },
    "choose": {
     "says": "Choose a town"
    },
    "set-course": {
     "says": "Set course"
    },
    "close": {
     "says": "Back to the ship"
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "planning.late",
   "scenario": "planning",
   "step": "late",
   "about": "Choose Saint Brae",
   "light": "paper",
   "frame": "frames/morning.webp",
   "state": {
    "now": "13:20",
    "gas": 54,
    "letters": null,
    "forecast": true,
    "chosen": "brae",
    "course": "hollin"
   },
   "steps": [
    {
     "step": "reachable",
     "do": "Open the chart with letters for three towns and choose Carrow",
     "state": {
      "now": "13:20",
      "gas": 54,
      "letters": null,
      "forecast": true,
      "chosen": "carrow",
      "course": "hollin"
     }
    },
    {
     "step": "late",
     "do": "Choose Saint Brae",
     "state": {
      "chosen": "brae"
     }
    }
   ],
   "world": {},
   "shows": {
    "map": {
     "says": [
      "Hollin",
      "Carrow",
      "Saint Brae",
      "Ostrel"
     ],
     "chosen": "brae",
     "course": "hollin"
    },
    "sack": {
     "says": [
      "Hollin",
      "13:42",
      "Saint Brae",
      "13:55",
      "Carrow",
      "14:10",
      "27 letters"
     ],
     "rows": [
      {
       "town": "hollin",
       "name": "Hollin",
       "letters": 12,
       "due": "13:42",
       "left": "22 min"
      },
      {
       "town": "brae",
       "name": "Saint Brae",
       "letters": 6,
       "due": "13:55",
       "left": "35 min"
      },
      {
       "town": "carrow",
       "name": "Carrow",
       "letters": 9,
       "due": "14:10",
       "left": "50 min"
      }
     ]
    },
    "town": {
     "says": [
      "Saint Brae",
      "17 km",
      "50 min",
      "23 %",
      "54 %",
      "15 min late",
      "no gas here"
     ],
     "need": 23,
     "have": 54,
     "late": true,
     "refill": false,
     "km": "17 km",
     "time": "50 min",
     "arrive": "15 min late"
    },
    "weather": {
     "says": [
      "Storm from the west",
      "about 15:00"
     ]
    },
    "choose": {
     "says": "Choose a town"
    },
    "set-course": {
     "says": "Set course"
    },
    "close": {
     "says": "Back to the ship"
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "planning.too-far",
   "scenario": "planning",
   "step": "too-far",
   "about": "Choose Ostrel",
   "light": "paper",
   "frame": "frames/morning.webp",
   "state": {
    "now": "13:20",
    "gas": 54,
    "letters": null,
    "forecast": true,
    "chosen": "ostrel",
    "course": "hollin"
   },
   "steps": [
    {
     "step": "reachable",
     "do": "Open the chart with letters for three towns and choose Carrow",
     "state": {
      "now": "13:20",
      "gas": 54,
      "letters": null,
      "forecast": true,
      "chosen": "carrow",
      "course": "hollin"
     }
    },
    {
     "step": "late",
     "do": "Choose Saint Brae",
     "state": {
      "chosen": "brae"
     }
    },
    {
     "step": "too-far",
     "do": "Choose Ostrel",
     "state": {
      "chosen": "ostrel"
     }
    }
   ],
   "world": {},
   "shows": {
    "map": {
     "says": [
      "Hollin",
      "Carrow",
      "Saint Brae",
      "Ostrel"
     ],
     "chosen": "ostrel",
     "course": "hollin"
    },
    "sack": {
     "says": [
      "Hollin",
      "13:42",
      "Saint Brae",
      "13:55",
      "Carrow",
      "14:10",
      "27 letters"
     ],
     "rows": [
      {
       "town": "hollin",
       "name": "Hollin",
       "letters": 12,
       "due": "13:42",
       "left": "22 min"
      },
      {
       "town": "brae",
       "name": "Saint Brae",
       "letters": 6,
       "due": "13:55",
       "left": "35 min"
      },
      {
       "town": "carrow",
       "name": "Carrow",
       "letters": 9,
       "due": "14:10",
       "left": "50 min"
      }
     ]
    },
    "town": {
     "says": [
      "Ostrel",
      "34 km",
      "1 h 15",
      "61 %",
      "54 %",
      "no letters",
      "gas sold here"
     ],
     "need": 61,
     "have": 54,
     "late": false,
     "refill": true,
     "km": "34 km",
     "time": "1 h 15",
     "arrive": "no letters"
    },
    "weather": {
     "says": [
      "Storm from the west",
      "about 15:00"
     ]
    },
    "choose": {
     "says": "Choose a town"
    },
    "set-course": {
     "says": "Set course",
     "blocked": "not-enough-gas"
    },
    "close": {
     "says": "Back to the ship"
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "planning.empty",
   "scenario": "planning",
   "step": "empty",
   "about": "Open the chart with an empty sack, before anyone has reported",
   "light": "paper",
   "frame": "frames/morning.webp",
   "state": {
    "now": "13:20",
    "gas": 54,
    "letters": [],
    "forecast": null,
    "chosen": "hollin",
    "course": null
   },
   "steps": [
    {
     "step": "reachable",
     "do": "Open the chart with letters for three towns and choose Carrow",
     "state": {
      "now": "13:20",
      "gas": 54,
      "letters": null,
      "forecast": true,
      "chosen": "carrow",
      "course": "hollin"
     }
    },
    {
     "step": "late",
     "do": "Choose Saint Brae",
     "state": {
      "chosen": "brae"
     }
    },
    {
     "step": "too-far",
     "do": "Choose Ostrel",
     "state": {
      "chosen": "ostrel"
     }
    },
    {
     "step": "empty",
     "do": "Open the chart with an empty sack, before anyone has reported",
     "state": {
      "letters": [],
      "chosen": "hollin",
      "course": null,
      "forecast": null
     }
    }
   ],
   "world": {},
   "shows": {
    "map": {
     "says": [
      "Hollin",
      "Carrow",
      "Saint Brae",
      "Ostrel"
     ],
     "chosen": "hollin",
     "course": null
    },
    "sack": {
     "says": [
      "The sack is empty",
      "Ask at a town"
     ],
     "state": "empty",
     "rows": []
    },
    "town": {
     "says": [
      "Hollin",
      "6 km",
      "14 min",
      "8 %",
      "54 %",
      "no letters",
      "gas sold here"
     ],
     "need": 8,
     "have": 54,
     "late": false,
     "refill": true,
     "km": "6 km",
     "time": "14 min",
     "arrive": "no letters"
    },
    "choose": {
     "says": "Choose a town"
    },
    "set-course": {
     "says": "Set course"
    },
    "close": {
     "says": "Back to the ship"
    }
   },
   "frame_size": [
    2560,
    1080
   ]
  },
  {
   "name": "planning.current",
   "scenario": "planning",
   "step": "current",
   "about": "Choose the town the ship is already flying to",
   "light": "paper",
   "frame": "frames/morning.webp",
   "state": {
    "now": "13:20",
    "gas": 54,
    "letters": null,
    "forecast": true,
    "chosen": "hollin",
    "course": "hollin"
   },
   "steps": [
    {
     "step": "reachable",
     "do": "Open the chart with letters for three towns and choose Carrow",
     "state": {
      "now": "13:20",
      "gas": 54,
      "letters": null,
      "forecast": true,
      "chosen": "carrow",
      "course": "hollin"
     }
    },
    {
     "step": "late",
     "do": "Choose Saint Brae",
     "state": {
      "chosen": "brae"
     }
    },
    {
     "step": "too-far",
     "do": "Choose Ostrel",
     "state": {
      "chosen": "ostrel"
     }
    },
    {
     "step": "empty",
     "do": "Open the chart with an empty sack, before anyone has reported",
     "state": {
      "letters": [],
      "chosen": "hollin",
      "course": null,
      "forecast": null
     }
    },
    {
     "step": "current",
     "do": "Choose the town the ship is already flying to",
     "state": {
      "letters": null,
      "forecast": true,
      "chosen": "hollin",
      "course": "hollin"
     }
    }
   ],
   "world": {},
   "shows": {
    "map": {
     "says": [
      "Hollin",
      "Carrow",
      "Saint Brae",
      "Ostrel"
     ],
     "chosen": "hollin",
     "course": "hollin"
    },
    "sack": {
     "says": [
      "Hollin",
      "13:42",
      "27 letters"
     ],
     "state": "normal",
     "rows": [
      {
       "town": "hollin",
       "name": "Hollin",
       "letters": 12,
       "due": "13:42",
       "left": "22 min"
      },
      {
       "town": "brae",
       "name": "Saint Brae",
       "letters": 6,
       "due": "13:55",
       "left": "35 min"
      },
      {
       "town": "carrow",
       "name": "Carrow",
       "letters": 9,
       "due": "14:10",
       "left": "50 min"
      }
     ]
    },
    "town": {
     "says": [
      "Hollin",
      "6 km",
      "14 min",
      "8 %",
      "54 %",
      "8 min early",
      "gas sold here"
     ],
     "need": 8,
     "have": 54,
     "late": false,
     "refill": true,
     "km": "6 km",
     "time": "14 min",
     "arrive": "8 min early"
    },
    "choose": {
     "says": "Choose a town"
    },
    "close": {
     "says": "Back to the ship"
    },
    "weather": {
     "says": [
      "Storm from the west",
      "about 15:00"
     ]
    }
   },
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
    "map": {
     "kind": "picture",
     "question": "Where are the towns, and which way does the wind push?",
     "says": "The ship, the towns the pilot has heard of, the winds reported today, the course being weighed, and how far the gas aboard would reach",
     "source": "game/post.js:TOWNS",
     "appears": "always",
     "hidden": "Towns nobody has named yet, and peaks that have not been seen"
    },
    "sack": {
     "kind": "list",
     "question": "What do I owe, and what is most urgent?",
     "says": "Letters aboard by town and the time they are due, the most urgent first",
     "source": "game/post.js:sack",
     "appears": "always",
     "missed": "Letters arrive late"
    },
    "town": {
     "kind": "reading",
     "question": "Is this town worth the flight?",
     "says": "Distance, flying time, gas needed beside gas aboard, arrival against the due time, and whether gas can be had there",
     "source": "game/post.js:flight",
     "appears": "always"
    },
    "weather": {
     "kind": "reading",
     "question": "What will get in the way?",
     "says": "The newest report and what it expects, marked as a forecast",
     "source": "game/post.js:forecast",
     "appears": "a town has reported",
     "hidden": "Whether the forecast is right"
    },
    "choose": {
     "kind": "action",
     "verb": "Choose a town",
     "input": "choose",
     "gesture": "press, or point",
     "source": "game/post.js:TOWNS",
     "command": "game/post.js:choose",
     "appears": "always",
     "results": {
      "done": "the other town's figures and course are shown. Nothing else changes"
     }
    },
    "set-course": {
     "kind": "action",
     "verb": "Set course",
     "input": "use",
     "gesture": "press",
     "source": "game/post.js:refuses",
     "command": "game/post.js:setCourse",
     "appears": "a town other than the current course is chosen",
     "blocked": {
      "not-enough-gas": {
       "when": "the flight needs more than the gas aboard less a tenth",
       "says": "Not enough gas"
      }
     },
     "results": {
      "done": "the ship turns to the new town and the chart closes"
     }
    },
    "close": {
     "kind": "action",
     "verb": "Back to the ship",
     "input": "back",
     "gesture": "press",
     "source": "none yet",
     "appears": "always",
     "results": {
      "done": "the chart closes and the course stays as it was"
     }
    }
   },
   "shows": {
    "planning.reachable": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "carrow",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 letters"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Carrow",
       "11 km",
       "24 min",
       "14 %",
       "54 %",
       "26 min early",
       "gas sold here"
      ],
      "need": 14,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "11 km",
      "time": "24 min",
      "arrive": "26 min early"
     },
     "weather": {
      "says": [
       "Storm from the west",
       "about 15:00"
      ]
     },
     "choose": {
      "says": "Choose a town"
     },
     "set-course": {
      "says": "Set course"
     },
     "close": {
      "says": "Back to the ship"
     }
    },
    "planning.late": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "brae",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 letters"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Saint Brae",
       "17 km",
       "50 min",
       "23 %",
       "54 %",
       "15 min late",
       "no gas here"
      ],
      "need": 23,
      "have": 54,
      "late": true,
      "refill": false,
      "km": "17 km",
      "time": "50 min",
      "arrive": "15 min late"
     },
     "weather": {
      "says": [
       "Storm from the west",
       "about 15:00"
      ]
     },
     "choose": {
      "says": "Choose a town"
     },
     "set-course": {
      "says": "Set course"
     },
     "close": {
      "says": "Back to the ship"
     }
    },
    "planning.too-far": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "ostrel",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 letters"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Ostrel",
       "34 km",
       "1 h 15",
       "61 %",
       "54 %",
       "no letters",
       "gas sold here"
      ],
      "need": 61,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "34 km",
      "time": "1 h 15",
      "arrive": "no letters"
     },
     "weather": {
      "says": [
       "Storm from the west",
       "about 15:00"
      ]
     },
     "choose": {
      "says": "Choose a town"
     },
     "set-course": {
      "says": "Set course",
      "blocked": "not-enough-gas"
     },
     "close": {
      "says": "Back to the ship"
     }
    },
    "planning.empty": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "hollin",
      "course": null
     },
     "sack": {
      "says": [
       "The sack is empty",
       "Ask at a town"
      ],
      "state": "empty",
      "rows": []
     },
     "town": {
      "says": [
       "Hollin",
       "6 km",
       "14 min",
       "8 %",
       "54 %",
       "no letters",
       "gas sold here"
      ],
      "need": 8,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "6 km",
      "time": "14 min",
      "arrive": "no letters"
     },
     "choose": {
      "says": "Choose a town"
     },
     "set-course": {
      "says": "Set course"
     },
     "close": {
      "says": "Back to the ship"
     }
    },
    "planning.current": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "hollin",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "27 letters"
      ],
      "state": "normal",
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Hollin",
       "6 km",
       "14 min",
       "8 %",
       "54 %",
       "8 min early",
       "gas sold here"
      ],
      "need": 8,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "6 km",
      "time": "14 min",
      "arrive": "8 min early"
     },
     "choose": {
      "says": "Choose a town"
     },
     "close": {
      "says": "Back to the ship"
     },
     "weather": {
      "says": [
       "Storm from the west",
       "about 15:00"
      ]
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
    "map": {
     "kind": "picture",
     "question": "Where are the towns, and which way does the wind push?",
     "says": "The ship, the towns the pilot has heard of, the winds reported today, the course being weighed, and how far the gas aboard would reach",
     "source": "game/post.js:TOWNS",
     "appears": "always",
     "hidden": "Towns nobody has named yet, and peaks that have not been seen"
    },
    "sack": {
     "kind": "list",
     "question": "What do I owe, and what is most urgent?",
     "says": "Letters aboard by town and the time they are due, the most urgent first",
     "source": "game/post.js:sack",
     "appears": "always",
     "missed": "Letters arrive late"
    },
    "town": {
     "kind": "reading",
     "question": "Is this town worth the flight?",
     "says": "Distance, flying time, gas needed beside gas aboard, arrival against the due time, and whether gas can be had there",
     "source": "game/post.js:flight",
     "appears": "always"
    },
    "weather": {
     "kind": "reading",
     "question": "What will get in the way?",
     "says": "The newest report and what it expects, marked as a forecast",
     "source": "game/post.js:forecast",
     "appears": "a town has reported",
     "hidden": "Whether the forecast is right"
    },
    "choose": {
     "kind": "action",
     "verb": "Choose a town",
     "input": "choose",
     "gesture": "press, or point",
     "source": "game/post.js:TOWNS",
     "command": "game/post.js:choose",
     "appears": "always",
     "results": {
      "done": "the other town's figures and course are shown. Nothing else changes"
     }
    },
    "set-course": {
     "kind": "action",
     "verb": "Set course",
     "input": "use",
     "gesture": "press",
     "source": "game/post.js:refuses",
     "command": "game/post.js:setCourse",
     "appears": "a town other than the current course is chosen",
     "blocked": {
      "not-enough-gas": {
       "when": "the flight needs more than the gas aboard less a tenth",
       "says": "Not enough gas"
      }
     },
     "results": {
      "done": "the ship turns to the new town and the chart closes"
     }
    },
    "close": {
     "kind": "action",
     "verb": "Back to the ship",
     "input": "back",
     "gesture": "press",
     "source": "none yet",
     "appears": "always",
     "results": {
      "done": "the chart closes and the course stays as it was"
     }
    }
   },
   "shows": {
    "planning.reachable": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "carrow",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 letters"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Carrow",
       "11 km",
       "24 min",
       "14 %",
       "54 %",
       "26 min early",
       "gas sold here"
      ],
      "need": 14,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "11 km",
      "time": "24 min",
      "arrive": "26 min early"
     },
     "weather": {
      "says": [
       "Storm from the west",
       "about 15:00"
      ]
     },
     "choose": {
      "says": "Choose a town"
     },
     "set-course": {
      "says": "Set course"
     },
     "close": {
      "says": "Back to the ship"
     }
    },
    "planning.late": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "brae",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 letters"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Saint Brae",
       "17 km",
       "50 min",
       "23 %",
       "54 %",
       "15 min late",
       "no gas here"
      ],
      "need": 23,
      "have": 54,
      "late": true,
      "refill": false,
      "km": "17 km",
      "time": "50 min",
      "arrive": "15 min late"
     },
     "weather": {
      "says": [
       "Storm from the west",
       "about 15:00"
      ]
     },
     "choose": {
      "says": "Choose a town"
     },
     "set-course": {
      "says": "Set course"
     },
     "close": {
      "says": "Back to the ship"
     }
    },
    "planning.too-far": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "ostrel",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 letters"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Ostrel",
       "34 km",
       "1 h 15",
       "61 %",
       "54 %",
       "no letters",
       "gas sold here"
      ],
      "need": 61,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "34 km",
      "time": "1 h 15",
      "arrive": "no letters"
     },
     "weather": {
      "says": [
       "Storm from the west",
       "about 15:00"
      ]
     },
     "choose": {
      "says": "Choose a town"
     },
     "set-course": {
      "says": "Set course",
      "blocked": "not-enough-gas"
     },
     "close": {
      "says": "Back to the ship"
     }
    },
    "planning.empty": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "hollin",
      "course": null
     },
     "sack": {
      "says": [
       "The sack is empty",
       "Ask at a town"
      ],
      "state": "empty",
      "rows": []
     },
     "town": {
      "says": [
       "Hollin",
       "6 km",
       "14 min",
       "8 %",
       "54 %",
       "no letters",
       "gas sold here"
      ],
      "need": 8,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "6 km",
      "time": "14 min",
      "arrive": "no letters"
     },
     "choose": {
      "says": "Choose a town"
     },
     "set-course": {
      "says": "Set course"
     },
     "close": {
      "says": "Back to the ship"
     }
    },
    "planning.current": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "hollin",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "27 letters"
      ],
      "state": "normal",
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Hollin",
       "6 km",
       "14 min",
       "8 %",
       "54 %",
       "8 min early",
       "gas sold here"
      ],
      "need": 8,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "6 km",
      "time": "14 min",
      "arrive": "8 min early"
     },
     "choose": {
      "says": "Choose a town"
     },
     "close": {
      "says": "Back to the ship"
     },
     "weather": {
      "says": [
       "Storm from the west",
       "about 15:00"
      ]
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
    "map": {
     "kind": "picture",
     "question": "Where are the towns, and which way does the wind push?",
     "says": "The ship, the towns the pilot has heard of, the winds reported today, the course being weighed, and how far the gas aboard would reach",
     "source": "game/post.js:TOWNS",
     "appears": "always",
     "hidden": "Towns nobody has named yet, and peaks that have not been seen"
    },
    "sack": {
     "kind": "list",
     "question": "What do I owe, and what is most urgent?",
     "says": "Letters aboard by town and the time they are due, the most urgent first",
     "source": "game/post.js:sack",
     "appears": "always",
     "missed": "Letters arrive late"
    },
    "town": {
     "kind": "reading",
     "question": "Is this town worth the flight?",
     "says": "Distance, flying time, gas needed beside gas aboard, arrival against the due time, and whether gas can be had there",
     "source": "game/post.js:flight",
     "appears": "always"
    },
    "weather": {
     "kind": "reading",
     "question": "What will get in the way?",
     "says": "The newest report and what it expects, marked as a forecast",
     "source": "game/post.js:forecast",
     "appears": "a town has reported",
     "hidden": "Whether the forecast is right"
    },
    "choose": {
     "kind": "action",
     "verb": "Ort wählen",
     "input": "choose",
     "gesture": "drücken oder zeigen",
     "source": "game/post.js:TOWNS",
     "command": "game/post.js:choose",
     "appears": "always",
     "results": {
      "done": "the other town's figures and course are shown. Nothing else changes"
     }
    },
    "set-course": {
     "kind": "action",
     "verb": "Kurs setzen",
     "input": "use",
     "gesture": "drücken",
     "source": "game/post.js:refuses",
     "command": "game/post.js:setCourse",
     "appears": "a town other than the current course is chosen",
     "blocked": {
      "not-enough-gas": {
       "when": "the flight needs more than the gas aboard less a tenth",
       "says": "Nicht genug Gas"
      }
     },
     "results": {
      "done": "the ship turns to the new town and the chart closes"
     }
    },
    "close": {
     "kind": "action",
     "verb": "Zurück zum Schiff",
     "input": "back",
     "gesture": "drücken",
     "source": "none yet",
     "appears": "always",
     "results": {
      "done": "the chart closes and the course stays as it was"
     }
    }
   },
   "shows": {
    "planning.reachable": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "carrow",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 Briefe"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Carrow",
       "11 km",
       "24 min",
       "14 %",
       "54 %",
       "26 min voraus",
       "hier gibt es Gas"
      ],
      "need": 14,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "11 km",
      "time": "24 min",
      "arrive": "26 min early"
     },
     "weather": {
      "says": [
       "Sturm aus Westen",
       "gegen 15:00"
      ]
     },
     "choose": {
      "says": "Ort wählen"
     },
     "set-course": {
      "says": "Kurs setzen"
     },
     "close": {
      "says": "Zurück zum Schiff"
     }
    },
    "planning.late": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "brae",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 Briefe"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Saint Brae",
       "17 km",
       "50 min",
       "23 %",
       "54 %",
       "15 min Verzug",
       "hier kein Gas"
      ],
      "need": 23,
      "have": 54,
      "late": true,
      "refill": false,
      "km": "17 km",
      "time": "50 min",
      "arrive": "15 min late"
     },
     "weather": {
      "says": [
       "Sturm aus Westen",
       "gegen 15:00"
      ]
     },
     "choose": {
      "says": "Ort wählen"
     },
     "set-course": {
      "says": "Kurs setzen"
     },
     "close": {
      "says": "Zurück zum Schiff"
     }
    },
    "planning.too-far": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "ostrel",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "Saint Brae",
       "13:55",
       "Carrow",
       "14:10",
       "27 Briefe"
      ],
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Ostrel",
       "34 km",
       "1 h 15",
       "61 %",
       "54 %",
       "keine Briefe",
       "hier gibt es Gas"
      ],
      "need": 61,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "34 km",
      "time": "1 h 15",
      "arrive": "no letters"
     },
     "weather": {
      "says": [
       "Sturm aus Westen",
       "gegen 15:00"
      ]
     },
     "choose": {
      "says": "Ort wählen"
     },
     "set-course": {
      "says": "Kurs setzen",
      "blocked": "not-enough-gas"
     },
     "close": {
      "says": "Zurück zum Schiff"
     }
    },
    "planning.empty": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "hollin",
      "course": null
     },
     "sack": {
      "says": [
       "Der Sack ist leer",
       "Frag in einem Ort nach"
      ],
      "state": "empty",
      "rows": []
     },
     "town": {
      "says": [
       "Hollin",
       "6 km",
       "14 min",
       "8 %",
       "54 %",
       "keine Briefe",
       "hier gibt es Gas"
      ],
      "need": 8,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "6 km",
      "time": "14 min",
      "arrive": "no letters"
     },
     "choose": {
      "says": "Ort wählen"
     },
     "set-course": {
      "says": "Kurs setzen"
     },
     "close": {
      "says": "Zurück zum Schiff"
     }
    },
    "planning.current": {
     "map": {
      "says": [
       "Hollin",
       "Carrow",
       "Saint Brae",
       "Ostrel"
      ],
      "chosen": "hollin",
      "course": "hollin"
     },
     "sack": {
      "says": [
       "Hollin",
       "13:42",
       "27 Briefe"
      ],
      "state": "normal",
      "rows": [
       {
        "town": "hollin",
        "name": "Hollin",
        "letters": 12,
        "due": "13:42",
        "left": "22 min"
       },
       {
        "town": "brae",
        "name": "Saint Brae",
        "letters": 6,
        "due": "13:55",
        "left": "35 min"
       },
       {
        "town": "carrow",
        "name": "Carrow",
        "letters": 9,
        "due": "14:10",
        "left": "50 min"
       }
      ]
     },
     "town": {
      "says": [
       "Hollin",
       "6 km",
       "14 min",
       "8 %",
       "54 %",
       "8 min voraus",
       "hier gibt es Gas"
      ],
      "need": 8,
      "have": 54,
      "late": false,
      "refill": true,
      "km": "6 km",
      "time": "14 min",
      "arrive": "8 min early"
     },
     "choose": {
      "says": "Ort wählen"
     },
     "close": {
      "says": "Zurück zum Schiff"
     },
     "weather": {
      "says": [
       "Sturm aus Westen",
       "gegen 15:00"
      ]
     }
    }
   }
  }
 }
};
