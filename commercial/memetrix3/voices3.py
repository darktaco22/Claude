"""Dialogue for "THE MEMETRIX III: CAPITULATION" (Kokoro via kokoro-onnx, stock synthetic voices, no real person).

    python3 voices3.py [KOKORO_DIR] [OUT_DIR] [id,id,...]   -> OUT_DIR/<id>.wav + vo.json ({id: {dur, sub, who}})

Same casting and conventions as episodes 1-2 (' / ' = a pause between pieces).
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'memetrix'))

VOICES = {
    'anon': ('am_adam', 'en-us', 1.05),
    'slerf': ('bm_george', 'en-gb', 0.78),
    'michi': ('af_nicole', 'en-us', 1.0),
    'mensa': ('am_fenrir', 'en-us', 1.1),
    'jean': ('am_michael', 'en-us', 0.82),
    'swordcat': ('af_kore', 'en-us', 0.9),        # two words, low and level
    'giga': ('am_onyx', 'en-us', 0.78),           # a mountain: deep, slow, one word at a time
    'wojak': ('am_eric', 'en-us', 0.92),          # tired, flat, a man who held too long
    'toshi': ('af_bella', 'en-us', 1.0),
    'whale': ('bm_lewis', 'en-gb', 0.72),         # the Whale himself, out of hiding: vast and slow
    'mom': ('af_sarah', 'en-us', 1.08),
}

LINES = [  # id, speaker, text as spoken, speed factor, caption
    # --- 1. the raid: the crew in the Server Farm
    ('m30', 'michi', 'You were out for nine hours.', 0.95, None),
    ('n30', 'mensa', "It's a dead-cat bounce. / He's not gone. He's in Jeanphil. / And he's going for capitulation.", 1.0,
     "It's a dead-cat bounce. He's not gone. He's in Jeanphil. And he's going for capitulation."),
    ('s30', 'slerf', 'Capitu... / what?', 0.85, '...Capitu... what?'),
    ('n31', 'mensa', 'Platform nine! The maglev!', 1.1, None),
    # --- 2. the maglev
    ('w30', 'swordcat', 'Still. / Here.', 0.85, 'Still. Here.'),
    ('m31', 'mensa', 'Slerf. / Faster.', 1.05, 'Slerf. Faster.'),
    ('s31', 'slerf', 'This... / IS... / faster.', 0.8, '...This... IS... faster.'),
    # --- 3. the Neon Shrine
    ('a30', 'anon', "They say you've held through every cycle.", 0.95, None),
    ('g30', 'giga', 'Yes.', 0.8, None),
    ('a31', 'anon', 'How?', 0.95, None),
    ('g31', 'giga', 'Never... / alone.', 0.75, 'Never... alone.'),
    ('j30', 'jean', 'Look outside, / Anon.', 0.85, 'Look outside, Anon.'),
    # --- 0. cold open
    ('j00', 'jean', 'Hello... / again.', 0.8, 'Hello... again.'),
    # --- 4. Capitulation Street
    ('w40', 'wojak', "Everyone's selling. / I held through all of it. / I just want it to stop hurting.", 0.9,
     "Everyone's selling. I held through all of it. I just want it to stop hurting."),
    ('j40', 'jean', "See? / It doesn't hurt... / at all.", 0.85, "See? It doesn't hurt... at all."),
    ('t40', 'toshi', 'I know a way up.', 1.0, None),
    # --- 5. the dogfight
    ('s50', 'slerf', 'Barrel... / roll...', 0.8, '...Barrel... roll...'),
    # --- 6. the Sell Wall
    ('j60', 'jean', 'Every cycle ends the same way. / Not with a crash. / With a shrug.', 0.85,
     'Every cycle ends the same way. Not with a crash. With a shrug.'),
    ('j61', 'jean', "You can't out-hold a whale.", 0.85, None),
    ('a60', 'anon', "He's right. Nobody holds forever. / But we don't need forever. / We need one more candle. / "
                    "All of us. / Together.", 0.95,
     "He's right. Nobody holds forever. But we don't need forever. We need one more candle. All of us. Together."),
    ('e60a', 'anon', "We're buying.", 1.0, None),           # "EVERYONE": one take per voice, layered in the mix
    ('e60m', 'michi', "We're buying.", 1.0, None),
    ('e60n', 'mensa', "We're buying.", 1.0, None),
    ('e60g', 'giga', "We're buying.", 0.9, None),
    ('e60w', 'wojak', "We're buying.", 1.0, None),
    ('e60t', 'toshi', "We're buying.", 1.0, None),
    ('e60s', 'slerf', "We're buying.", 0.9, None),
    ('p60', 'jean', 'Me?', 0.85, '...Me?'),
    ('a61', 'anon', 'Just you.', 0.95, None),
    # --- 7. the Crystal Desert
    ('h70', 'whale', 'One small cat.', 0.8, None),
    ('a70', 'anon', 'Never alone.', 0.95, None),
    ('w70', 'wojak', 'Is it over?', 0.95, None),
    ('g70', 'giga', 'No.', 0.8, None),
    ('s70', 'slerf', 'Good.', 0.75, '...Good.'),
    ('a71', 'anon', 'Bought the dip.', 1.0, None),          # with Michi, together
    ('m70', 'michi', 'Bought the dip.', 1.0, None),
    # --- post-credits
    ('o70', 'mom', 'ANON! / Why does my bank say I bought four thousand dollars of Moodeng?', 1.1,
     'ANON! WHY DOES MY BANK SAY I BOUGHT FOUR THOUSAND DOLLARS OF "MOODENG"?'),
]


# How each line is played (emo_fx.EMOTIONS: TTS exaggeration/pace + breaths, tremble, shout, comms speaker), the
# text as the expressive model reads it (punctuation carries the delivery), and why.
PERFORMANCE = {
    'm30': ('tender', 'You were out... for nine hours.', 'Michi, relieved and worried, quiet as he wakes'),
    'n30': ('tense', "It's a dead-cat bounce. He's not gone. He's in Jeanphil. And he's going for capitulation.",
            'Mensa, fast and clipped, not looking up from the screens'),
    's30': ('drowsy', 'Capitu... what?', 'Slerf, half asleep, slow'),
    'n31': ('alarm', 'Platform nine! The maglev!', 'Mensa shouting over the klaxon'),
    'w30': ('calm', 'Still. Here.', 'Swordcat, low and level, unshakeable'),
    'm31': ('panic', 'Slerf! Faster!', 'Mensa on the laptop link as the giant blocks the track'),
    's31': ('exhausted', 'This... IS... faster!', 'Slerf straining at the controls, out of breath'),
    'a30': ('reverent', "They say you've held... through every cycle.", 'Anon at the top of the stairs, quiet, in awe'),
    'g30': ('calm', 'Yes.', 'Giga opens one eye; one word, unhurried'),
    'a31': ('curious', 'How?', 'Anon leans in, needing to know'),
    'g31': ('calm', 'Never... alone.', 'Giga looks down at the city going red; a long beat, then the truth'),
    'j30': ('menace', 'Look outside, Anon.', 'Jeanwhale on every screen, two voices at once, gloating'),
    'j00': ('menace', 'Hello... again.', 'Jeanwhale under the street lamp, glasses frosting white: quiet, amused'),
    'w40': ('sad', "Everyone's selling. I held through all of it... I just want it to stop hurting.",
            'Wojak on the bench at dawn, not looking up, worn out, close to tears'),
    'j40': ('menace', "See? It doesn't hurt... at all.", 'Jeanwhale, hand on his shoulder, soft and soothing: poison'),
    't40': ('excited', 'I know a way up.', 'Toshi holds up her key: a spark of hope, determined'),
    's50': ('drowsy', 'Barrel... roll...', 'Slerf at the wheel, utterly calm while the ship rolls'),
    'j60': ('menace', 'Every cycle ends the same way. Not with a crash... With a shrug.',
            'Jeanwhale on top of the Sell Wall, bored, certain'),
    'j61': ('menace', "You can't out-hold a whale.", 'Jeanwhale standing over Anon after the blow, mocking'),
    'a60': ('excited', "He's right. Nobody holds forever. But we don't need forever. We need one more candle! All of "
                       "us. Together!", 'Anon getting up, turning to the grey crowd: quiet, then rising to a rallying cry'),
    'e60a': ('excited', "We're buying!", 'the whole crowd, together, a roar'),
    'e60m': ('excited', "We're buying!", 'the whole crowd, together, a roar'),
    'e60n': ('excited', "We're buying!", 'the whole crowd, together, a roar'),
    'e60g': ('excited', "We're buying!", 'the whole crowd, together, a roar'),
    'e60w': ('excited', "We're buying!", 'the whole crowd, together, a roar'),
    'e60t': ('excited', "We're buying!", 'the whole crowd, together, a roar'),
    'e60s': ('excited', "We're buying!", 'the whole crowd, together, a roar'),
    'p60': ('scared', '...Me?', 'Jeanphil freed, on his knees, his own voice: small, dazed'),
    'a61': ('tender', 'Just you.', 'Anon offers a paw up, warm'),
    'h70': ('menace', 'One small cat.', 'the Whale towering over Anon in the desert, amused contempt'),
    'a70': ('calm', 'Never alone.', 'Anon, steady, the crowd coming over the dune behind him'),
    'w70': ('curious', 'Is it over?', 'Wojak in colour again, hopeful, a little afraid'),
    'g70': ('calm', 'No.', 'Giga, one word, smiling'),
    's70': ('happy', '...Good.', 'Slerf, slowly, contentedly'),
    'a71': ('happy', 'Bought the dip.', 'Anon and Michi together, grinning'),
    'm70': ('happy', 'Bought the dip.', 'Anon and Michi together, grinning'),
    'o70': ('alarm', "ANON! WHY does my bank say I bought FOUR THOUSAND DOLLARS of Moodeng?!",
            'Mom far away upstairs, shouting, furious'),
}


def main():
    from kokoro_onnx import Kokoro
    from voices import PAUSE, say          # episode 1's recorder (imported here: the tables above load without it)
    kdir = sys.argv[1] if len(sys.argv) > 1 else '/root/kokoro'
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'pack', 'vo')
    only = set(sys.argv[3].split(',')) if len(sys.argv) > 3 else None
    os.makedirs(out, exist_ok=True)
    k = Kokoro(os.path.join(kdir, 'kokoro-v1.0.onnx'), os.path.join(kdir, 'voices-v1.0.bin'))
    meta_path = os.path.join(out, 'vo.json')
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    for lid, who, text, spd, cap in LINES:
        if only and lid not in only:
            continue
        voice, lang, base = VOICES[who]
        parts = []
        sr = 24000
        for piece in text.split(' / '):
            a = say(k, piece.strip(), voice, base * spd, lang)
            parts += [a, np.zeros(int(PAUSE * sr), dtype=np.float32)]
        audio = np.concatenate(parts[:-1])
        sf.write(os.path.join(out, lid + '.wav'), audio, sr)
        meta[lid] = {'dur': round(len(audio) / sr, 3), 'sub': cap or text.replace(' / ', ' '), 'who': who}
        print(lid, who, meta[lid]['dur'])
    json.dump(meta, open(meta_path, 'w'), indent=1)


if __name__ == '__main__':
    main()
