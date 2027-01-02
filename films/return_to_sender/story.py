"""The story of RETURN TO SENDER. Read this file before you look at the shots: it is the plan of the whole film."""

TITLE = "Return to Sender"

CARD = dict(
    hero="Rook, a courier who delivers letters to people who never come back",
    impossible="I deliver letters to people who never come back. Tonight, one of them wrote back.",
    object="one letter that Rook never sent",
    joke="What's rule two? Get good at rule one.",
    secret="The first sentence is not Rook's. Lark says it in the last shot, because now she is the one who writes.",
)

# the three voices were designed with these words, nobody was copied
CAST = {
    "rook": dict(
        voice="A young man in his early twenties, soft, warm and a little tired, low close voice, speaking quietly like he is telling a secret at night, natural American accent, cinematic",
        sample="I used to think nobody would notice if a letter got lost. Then I met the one person who did. And after that, nothing in this town was ever quiet again.",
        color="#FFFFFF",
        glow="#2A7BFF",
    ),
    "lark": dict(
        voice="A young woman around twenty, bright, playful and teasing, warm clear voice with a smile, quick and natural, American accent, cinematic acting",
        sample="Oh, come on, you call that running? My grandmother delivers faster than you, and she's been retired for nine years! Okay, okay. Give me the bag. I'll show you one more time.",
        color="#FFD36B",
        glow="#FF7A1A",
    ),
    "keeper": dict(
        voice="A gigantic ancient creature, extremely deep, slow, rumbling male voice, menacing, cinematic",
        sample="You should not have come here. Everything that is lost... belongs to me. And nothing... ever leaves.",
        color="#FF5148",
        glow="#A80010",
        size=150,
        shake=True,
        giant=True,
    ),
}

# id, who, text, how it is said
LINES = [
    ("f01", "rook", "I deliver letters to people who never come back.", ""),
    ("f02", "rook", "Tonight... one of them wrote back.", ""),
    ("f03", "rook", "Two years ago, I was the worst courier on the line.", "slightly amused"),
    ("f04", "lark", "Did you just lose all of them?", "shocked, laughing"),
    ("f05", "rook", "Not... all of them.", "embarrassed, out of breath"),
    ("f06", "rook", "Lark was the best. And she never let me forget it.", "fond, smiling"),
    ("f07", "lark", "Rule one. Every letter gets there.", "proud, teaching"),
    ("f08", "rook", "What's rule two?", "curious"),
    ("f09", "lark", "Get good at rule one.", "dry, teasing"),
    ("f10", "rook", "Every night, we walked the line to the last stop.", ""),
    ("f11", "rook", "The letters with no address, she folded into birds.", "tender"),
    ("f12", "lark", "If nobody knows where it goes, let it choose.", "gentle, dreamy"),
    ("f13", "rook", "I had one letter I never sent.", "quiet, shy"),
    ("f14", "lark", "Who's that for?", "curious, teasing"),
    ("f15", "rook", "Uh... nobody.", "nervous"),
    ("f16", "lark", "Lucky nobody.", "soft, a little sad, smiling"),
    ("f17", "rook", "That was the night the last stop opened.", "dark, serious"),
    ("f18", "lark", "Rook! Run!", "shouting, terrified"),
    ("f19", "rook", "It only closes from the inside.", "grave, quiet"),
    ("f20", "lark", "Rule two. Don't wait for me.", "holding back tears, brave"),
    ("f21", "rook", "So I didn't wait. I wrote.", "quiet, determined"),
    ("f22", "rook", "Every night. Seven hundred letters.", "tired"),
    ("f23", "rook", "She never answered one.", "heartbroken, almost a whisper"),
    ("f24", "rook", "Until tonight.", "breathless"),
    ("f25", "lark", "Do not come.", "whispering, scared"),
    ("f26", "rook", "Two years, and she still thought I followed rules.", "confident, a small smile"),
    ("f27", "keeper", "Every letter... stays.", ""),
    ("f28", "rook", "Then read mine.", "fearless, intense"),
    ("f29", "lark", "I said, don't wait for me!", "crying, angry and relieved"),
    ("f30", "rook", "You never said, don't write.", "out of breath, smiling"),
    ("f31", "rook", "But the door still needed somebody.", "sad, quiet"),
    ("f32", "rook", "Rule three.", "soft, calm"),
    ("f33", "lark", "Rook, don't!", "desperate, shouting"),
    ("f34", "rook", "Write back.", "gentle, smiling through tears"),
    ("f35", "lark", "I deliver letters to people who never come back.", "quiet, telling a secret at night"),
]

# shot, length in seconds, lines with their start, silence after the last word, color look
# These numbers are the finished timing of the film. A new film starts with rough ones, tools/timeline.py makes the exact ones.
SHOTS = [
    ("s01", 3.0, [("f01", 0.4)], 0, "night"),
    ("s02", 0.667, [("f02", 0.1)], 0, "night"),
    ("s03", 2.208, [], 0, "night"),
    ("s04", 0.75, [], 0, "night"),
    ("s05", 3.75, [("f03", 0.15)], 0, "day"),
    ("s06", 1.875, [("f04", 0.12)], 0, "day"),
    ("s07", 2.208, [("f05", 0.15)], 0, "day"),
    ("s08", 3.125, [("f06", 0.05)], 0, "day"),
    ("s09", 2.417, [("f07", 0.1)], 0, "day"),
    ("s10", 2.792, [("f08", 0.05), ("f09", 1.09)], 0, "day"),
    ("s11", 3.042, [("f10", 0.05)], 0, ("rain~.35", "sunset~.35", "snow~.35", "night")),
    ("s12", 3.167, [("f11", 0.05)], 0, "night"),
    ("s13", 3.167, [("f12", 0.15)], 0, "sunset~.55"),
    ("s14", 2.0, [("f13", 0.1)], 0, "sunset~.4"),
    ("s15", 2.958, [("f14", 0.05), ("f15", 1.25)], 0, "sunset"),
    ("s16", 1.875, [("f16", 0.25)], 0, "sunset"),
    ("s17", 2.917, [("f17", 0.3)], 0, "red"),
    ("s18", 1.625, [("f18", 0.05)], 0, "red"),
    ("s19", 2.542, [("f19", 0.4)], 0, "red"),
    ("s20", 1.042, [("f20", 0.25)], 0, "red"),
    ("s21", 1.792, [], 0, "red"),
    ("s22", 2.083, [], 0, "slam"),
    ("s23", 2.583, [("f21", 0.1)], 0, "night"),
    ("s24", 2.792, [("f22", 0.05)], 0, ("night", "rain~.15", "snow~.15", "dawn~.15", "sunset~.15")),
    ("s25", 2.208, [("f23", 0.25)], 0, "snow~.5"),
    ("s26", 1.708, [("f24", 0.25)], 0, "night"),
    ("s27", 2.125, [("f25", 0.45)], 0, "night"),
    ("s28a", 0.958, [("f26", 0.05)], 0, "night"),
    ("s28b", 2.375, [], 0, "gate"),
    ("s29", 1.5, [], 0, "grey~.35"),
    ("s30", 3.25, [("f27", 0.55)], 0, "grey"),
    ("s31", 1.708, [], 0, "grey"),
    ("s32", 2.0, [("f28", 0.55)], 0, "grey"),
    ("s33", 3.708, [], 0, ("blend", "grey", "gold", 1.35, 0.9)),
    ("s34", 1.5, [], 0, "gold"),
    ("s35", 2.375, [("f29", 0.1)], 0, "gold"),
    ("s36", 2.667, [("f30", 0.1)], 0, "gold"),
    ("s37", 2.5, [("f31", 0.15)], 0, "gold"),
    ("s38", 1.417, [("f32", 0.3)], 0, "gold"),
    ("s39", 1.417, [("f33", 0.15)], 0, "dawn"),
    ("s40", 2.083, [("f34", 0.35)], 0, "dawn~.25"),
    ("s41", 2.292, [], 0, "dawn~.5"),
    ("s42", 2.5, [], 0, "dawn~.45"),
    ("s43", 3.167, [("f35", 0.35)], 0, "night"),
    ("s44", 1.083, [], 0, "night"),
]

# the blows: shot -> (second, pictures in black and white, white flash after it)
HITS = {"s22": (0.24, 3), "s28b": (0.98, 2), "s29": (0.30, 0), "s31": (0.62, 3), "s33": (1.467, 2, 1.0), "s39": (0.12, 0)}

# captions: f13 sits lower, so that the address on the envelope can be read. f25 has none, the words stand on the paper already.
CAPTION_HEIGHT = {"f13": 0.742}
NO_CAPTION = {"f25"}

# music and effects are finished files in sound/, these numbers bring them back to the loudness of the film
LEVELS = {"music": 3.9, "effects": 4.57}
