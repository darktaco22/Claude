"""/root/qtts/bin/python refs.py [WHO,WHO] : one reference recording for every character (VoiceDesign from plain.WHO) -> /root/rej/ref/<WHO>_<take>.wav. locked.py then says every line in exactly that voice,
so a character no longer sounds like another actor in every line."""
import os
import sys

import soundfile as sf

from plain import WHO
REF = dict(
    PEPE="So I get there, right, and the guy goes, you need an appointment. An appointment. For a sandwich. I stood there for like twenty minutes. This is why I don't go outside.",
    CHILL="Yeah, I don't know, man. I was gonna go, but then I sat down. So, that was kind of the whole day. It was fine. I had some soup.",
    APU="Hey guys! Guess what! I found a bug, and I put him in my pocket, and now he lives there! His name is Kevin! He's my best friend!",
    BONK="What? No. I didn't touch his car. Somebody hit it with a bat, I don't know who. Could've been anybody. Why's everybody looking at me? Get out of here.",
    TERNUS="Hi everyone, and welcome. We are so excited to share this with you today. It's thinner, it's lighter, and honestly, we think you're going to love paying for it.",
    COOK="Good morning. I had a very nice walk today. I thought about money the entire time. It was very peaceful. Please close the door.",
    SUNDAR="Hello, good afternoon, please have a seat. We have looked at your application very carefully, and there is only one small problem. Actually, there are nine problems. Would you like some tea?",
    KYLE="Yeah, no, totally. I'm at work right now. I don't really know what we do here. There's a slide, though. So that's pretty sick.",
    TOLY="Okay so basically the bottleneck is the network, not the processor, right, so you just run everything in parallel and then you have a clock before consensus, and it's super simple, it's like four hundred milliseconds.",
    DOG="Hey there. Nice day, huh? The kitchen's a little warm this morning, but you know, you can't complain. Can I get you a coffee?",
    TESTER="Um, hi. So I've been here for a while now, and overall it's been okay. The food is not great. I would say three out of five.",
    CARD="The following program contains strong language and poor judgment. It should not be viewed by children, lawyers, or anybody who works in an office.")
if __name__ == '__main__':
    import torch
    from qwen_tts import Qwen3TTSModel
    O = '/root/rej/ref'
    os.makedirs(O, exist_ok=True)
    torch.set_num_threads(4)
    m = Qwen3TTSModel.from_pretrained('/root/qtts/vd', device_map='cpu', dtype=torch.float32)
    ids = sys.argv[1].split(',') if len(sys.argv) > 1 else list(REF)
    for k in range(int(os.environ.get('N', 2))):
        for q in range(0, len(ids), 4):
            b = [i for i in ids[q:q + 4] if not os.path.exists(f'{O}/{i}_{k}.wav')]
            if b:
                torch.manual_seed(40 + k * 7 + q)
                w, sr = m.generate_voice_design(text=[REF[i] for i in b], language=['English'] * len(b), instruct=[WHO[i] for i in b], max_new_tokens=190, do_sample=True, temperature=.8, top_p=1.0, repetition_penalty=1.05)
                for i, x in zip(b, w):
                    sf.write(f'{O}/{i}_{k}.wav', x, sr)
                print(k, b, [round(len(x) / sr, 1) for x in w], flush=True)
