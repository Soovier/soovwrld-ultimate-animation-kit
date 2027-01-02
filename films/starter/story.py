"""The story of the starter film. Copy this folder, rename it, and change the lines: this file is the whole plan of a film."""

TITLE = "My Shadow Came Home Before I Did"

# the story card: five lines, written before anything else
CARD = dict(
    hero="Milo, who walks home every evening and never looks down",
    impossible="My shadow came home before I did.",
    object="the house key",
    joke="It even ate my dinner.",
    secret="The one who tells the story is the shadow. Look at the floor in the very first shot: Milo has no shadow.",
)

# who speaks: how the voice sounds (for VoiceStudio or tools/voices.py), color of the captions and their glow
CAST = {
    "milo": dict(
        voice="A young man around twenty, low dry voice, calm and a little sleepy, speaking quietly and close, natural American accent, telling a strange story at night",
        sample="I know how that sounds. I would not believe me either. But I was there, and I was sober, and it was a Tuesday. So just let me finish.",
        color="#FFFFFF",
        glow="#18B57A",
    ),
    "shadow": dict(
        voice="A young man whispering very close to the microphone, dark, slow and amused, a hint of a smile, natural American accent",
        sample="You never look down, do you? All those years I did everything you did. I walked when you walked. And you never said thank you.",
        color="#C9A6FF",
        glow="#5A18D8",
    ),
}

# id, who, text, how it is said
LINES = [
    ("m1", "milo", "My shadow came home before I did.", "quiet, matter of fact"),
    ("m2", "milo", "It had my key.", "a little confused"),
    ("m3", "milo", "It even ate my dinner.", "flat, offended"),
    ("m4", "milo", "So I looked down.", "slow, careful"),
    ("m5", "shadow", "You're late.", "amused, close"),
    ("m6", "shadow", "My shadow came home before I did.", "whispering, smiling"),
]

# shot, shortest length in seconds, lines with their start, silence after the last word, color look
SHOTS = [
    ("s01", 2.6, [("m1", 0.35)], 0.15, "sunset~.7"),
    ("s02", 2.2, [], 0, "sunset~.8"),
    ("s03", 1.7, [("m2", 0.25)], 0.35, "sunset"),
    ("s04", 1.8, [("m3", 0.30)], 0.35, "sunset~.5"),
    ("s05", 2.0, [("m4", 0.10)], 0.75, "sunset~0"),
    ("s06", 1.6, [("m5", 0.45)], 0.25, "red"),
    ("s07", 2.6, [("m6", 0.35)], 0.15, "sunset~.7"),
]

# blows: shot -> (second, how many pictures turn black and white)
HITS = {"s06": (0.12, 3)}
