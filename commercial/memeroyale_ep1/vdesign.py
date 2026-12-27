"""/root/qtts/bin/python vdesign.py [id,id...] : the acted voices. Every character is a written description (Qwen3-TTS VoiceDesign, Apache-2.0), every line has its own
acting note; nobody real is imitated. TAKES takes a line -> $EP/vq/<id>_<take>.wav. Then vpick.py chooses and treats them.
Setup: python3 -m venv --system-site-packages /root/qtts; pip install qwen-tts; model Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign in /root/qtts/vd."""
import os
import sys
import time

WHO = dict(
    NARR='Older male narrator, deep, weathered, velvety baritone with gravel, close to the microphone, like the opening of an epic anime film.',
    PEPE='Male, early twenties, slightly husky mid-range voice with a rough edge, the underdog hero of an English anime dub. Natural, emotional acting.',
    CHILL='Male, late twenties, low, mellow, sleepy baritone, extremely relaxed, a hint of a smile, English anime dub.',
    APU='Little boy, about seven years old, high, bright, small and sweet voice, slightly squeaky, full of heart, English anime dub.',
    WHALE='Colossal ancient male villain, extremely deep, slow, cavernous bass voice, gravelly and menacing, English anime dub.',
    TROLL='Male trickster villain, thirties, nasal, sly, sing-song, smug and theatrical, always on the edge of laughing, English anime dub.',
    GIGA='Male, late thirties, very deep, resonant, calm chest voice, absolute quiet confidence, English anime dub.',
    FINE='Male, thirties, friendly, light tenor, cheerful on the surface and close to a breakdown underneath, English anime dub.')
#    id: (who, text, acting)
L = dict(
    n1=('NARR', "Candle City. Every green light here... is somebody's hope.", 'Slow and intimate, a long pause after the city name, wistful.'),
    c1=('CHILL', 'Rough night?', 'Soft, casual, kind, barely awake.'),
    p1=('PEPE', 'I gave him everything I had.', 'Exhausted and defeated, quiet, almost a sigh, the voice cracks a little at the end.'),
    p2=('PEPE', 'One damage.', 'Bitter, flat, hollow, muttered under the breath.'),
    c2=('CHILL', "One's not zero.", 'Warm, unhurried, quietly wise.'),
    a1=('APU', 'I saw it! You hit Giga Chad!', 'Bursting with excitement, breathless, almost shouting with joy.'),
    a2=('APU', "You're the greatest meme in the world!", 'Pure admiration, shouting with joy.'),
    w1=('WHALE', 'Sell.', 'One word, slow, heavy, a cold command that shakes the ground.'),
    f1=('FINE', 'This is fine.', 'Forced cheerfulness, nervous little laugh in the voice, everything is on fire.'),
    t1=('TROLL', 'Problem?', 'Drawn out, teasing, rising at the end, grinning.'),
    p3=('PEPE', "He's mine.", 'Low, dangerous, through clenched teeth.'),
    t2=('TROLL', "You're the one damage guy! Ha ha ha ha ha!", 'Recognises him, then bursts into loud, mean, delighted cackling.'),
    t3=('TROLL', "So... which one's real?", 'Whispered, playful, taunting, savouring it.'),
    p4=('PEPE', 'Found you.', 'Quiet, cold, suddenly calm, a smile in the voice.'),
    w2=('WHALE', 'Sell. It. All.', 'Three separate words, slow, enormous, each one louder than the last.'),
    p5=('PEPE', 'Apu!', 'Desperate scream across a street, terrified for a friend.'),
    a3=('APU', 'Pepe? Get up... Please...', 'Crying, tiny trembling voice, sobbing between the words.'),
    p6=('PEPE', 'I only did one.', 'Broken, weak whisper, close to tears, lying on the ground.'),
    a4=('APU', "I didn't sell.", 'Sniffling, small but determined, brave through tears.'),
    w3=('WHALE', 'Again.', 'Impatient, cold, thunderous.'),
    g1=('GIGA', 'You did one damage.', 'Calm, serious, respectful, slow.'),
    p7=('PEPE', 'Yeah... I know.', 'Ashamed, tired, looking away.'),
    g2=('GIGA', 'Nobody ever did one.', 'Quiet, with real respect and a hint of a smile, slow.'),
    g3=('GIGA', 'Ready?', 'Low, eager, confident, just before a charge.'),
    p8=('PEPE', 'All in!', 'Fierce battle shout, full power, fired up.'),
    a5=('APU', 'Everybody! Hold!', 'Shouting at the top of his lungs to a whole city, desperate and brave.'),
    w4=('WHALE', 'Wait. Wait!', 'The giant is suddenly afraid, voice shaking, panicking.'),
    p9=('PEPE', 'Hooooold!', 'One long, roaring battle scream at full power, sustained, the final attack.'),
    k1=('CHILL', "I didn't order fish.", 'Deadpan, mildly puzzled, completely calm.'),
    g4=('GIGA', 'Again tomorrow?', 'Relaxed, friendly, dry humour.'),
    p10=('PEPE', "Tomorrow I'm doing two.", 'Grinning, confident, warm, happy.'),
    x1=('WHALE', 'So... They woke up.', 'Slow, sinister, amused, from the dark.'),
    # battle voices for the fast fights
    y1=('PEPE', 'Haaaaah!', 'Furious battle cry, explosive, while charging.'),
    y2=('PEPE', 'Ora! Ra! Ra! Ra! Ra! Ra! Raaaah!', 'Extremely fast, furious battle shouts, one with every punch of a barrage, building up to a roar.'),
    y3=('PEPE', 'Ugh! Gah!', 'Hit hard in the stomach, pained grunts, winded.'),
    y4=('PEPE', 'Take this!', 'Screamed at full power while throwing the finishing punch.'),
    y5=('TROLL', 'Too slow! Too slow! Too slow!', 'Fast, sing-song, mocking, laughing while dodging.'),
    y6=('TROLL', 'Behind you.', 'Sudden close whisper, gleeful.'),
    y7=('TROLL', 'What? No! No, no, no!', 'The smugness collapses, shock, then real panic.'),
    y8=('TROLL', 'Hya! Ha! Ha! Ha! Hyah!', 'Fast fighting shouts, gleeful, vicious, one with every blow.'),
    y9=('GIGA', 'Hmph!', 'Short powerful grunt of effort, one mighty blow.'),
    y10=('GIGA', 'Go!', 'Short, deep, commanding shout.'),
)
# second tries for lines that came out wrong: other words around them, same character (takes 5, 6, 7)
RETAKE = dict(
    w1=('Sell. Everything.', 'A slow, heavy, bottomless command from a giant. Extremely low pitch, never shouting.'),
    w3=('Again. Do it again.', 'Impatient, cold, extremely low pitch, slow, a giant speaking.'),
    w4=('Wait. Wait! No, wait!', 'A giant with an extremely deep bass voice, suddenly afraid, pleading, still very low pitch.'),
    p5=('Ah-poo! Ah-poo!', 'He screams the name of his little friend across a street, terrified for him, raw voice.'),
    p9=('Hold! Hold! Hoooold!', 'Roaring battle scream at full power, raw voice, the last word very long.'),
    y1=('Haaah! Haaaaaaah!', 'Furious, explosive battle cry while charging, raw voice.'),
)
if __name__ == '__main__':
    import soundfile as sf
    import torch
    from qwen_tts import Qwen3TTSModel
    OUT = os.environ.get('EP', '/root/ep1') + '/vq'
    os.makedirs(OUT, exist_ok=True)
    torch.set_num_threads(int(os.environ.get('THREADS', 4)))
    m = Qwen3TTSModel.from_pretrained('/root/qtts/vd', device_map='cpu', dtype=torch.bfloat16)
    ids = sys.argv[1].split(',') if len(sys.argv) > 1 else list(L)
    T0 = time.time()
    again = bool(os.environ.get('RETAKES'))
    if again:
        L.update({i: (L[i][0], *RETAKE[i]) for i in RETAKE})
        ids = [i for i in ids if i in RETAKE]
    for k in range(5, 8) if again else range(int(os.environ.get('TAKES', 4))):
        B = [i for i in ids if not os.path.exists(f'{OUT}/{i}_{k}.wav')]
        for q in range(0, len(B), 6):
            b, t = B[q:q + 6], time.time()
            torch.manual_seed(100 + k * 17 + q)
            w, sr = m.generate_voice_design(text=[L[i][1] for i in b], language=['English'] * len(b), instruct=[WHO[L[i][0]] + ' ' + L[i][2] for i in b], max_new_tokens=90, do_sample=True, temperature=.9, top_p=1.0, repetition_penalty=1.05)
            for i, x in zip(b, w):
                sf.write(f'{OUT}/{i}_{k}.wav', x, sr)
            print(k, b, [round(len(x) / sr, 1) for x in w], round(time.time() - t), 's', round(time.time() - T0), 's total', flush=True)
