"""The second voice style (the user: the first one "still feels a bit anime styled"). No acting school: ordinary people talking, flat, fast, dry, a bit crude; feelings are underplayed, anger is
plain yelling. Notes are short, without "breathy, trembling, bursting with". Descriptions of invented people; no show's or person's voice is copied."""
T = ' Ordinary untrained speaking voice, not a voice actor, not theatrical, not dramatic. Flat, dry, quick everyday American speech, like an improvised comedy podcast.'
WHO = dict(
    CARD='Bored middle aged man reading a legal disclaimer off a sheet of paper. Flat monotone, no drama at all.',
    PEPE='Grumpy guy in his thirties, nasal, slightly hoarse, congested, permanently fed up, complains about everything.' + T,
    CHILL='Stoner in his thirties, slow, low, mumbling, monotone, could not care less.' + T,
    APU='Grown man doing a dumb, goofy, high pitched kid voice with a slight lisp, nasal, stupid and cheerful, for a crude cartoon.' + T,
    BONK='Blue collar guy in his forties from New Jersey, gruff, loud, nasal, short fuse, talks like a guy at a bar.' + T,
    TERNUS='Corporate middle manager, fifty, overly pleasant, plastic, reading a sales script.' + T,
    COOK='Man in his sixties with a mild Southern accent, slow, quiet, polite, completely emotionless.' + T,
    SUNDAR='Indian man in his fifties with a strong natural Indian accent. Ordinary speaking voice, polite, mild, matter of fact, like a friendly bank clerk. Not theatrical.',
    KYLE='Twenty three year old Californian frat bro, vocal fry, lazy, sounds half asleep at work.' + T,
    TOLY='Man, deep male voice, mid forties, low pitched chest voice, bearded systems engineer. Talks fast, flat, mumbling, no pauses.' + T,
    DOG='Guy in his forties, mild, pleasant, dull suburban dad voice.' + T,
    TESTER='Polite tired guy in his thirties.' + T,
    FAN='Random guy in his twenties in a crowd.' + T, WOMAN='Random woman in her thirties in a crowd.' + T, MOM='Annoyed suburban mother, nasal, Midwestern.' + T, BRO='Twenty five year old frat bro on a phone call at work, vocal fry, bored.' + T)
ACT = dict(c0='Monotone.', a01='Flat, reading bad news.', a02='Bored.', a03='Flat.', a04='Yelling, offended.', a05='Annoyed, obvious.', a06='Loud, stupid, cheerful.', a07='Losing his temper.', a08='Annoyed.', a09='Mumbling, unbothered.',
           b01='Pleasant sales pitch.', b02='Awkward.', b03='Pleasant.', b04='Plain statement.', b05='Pissed off, yelling.', b06='Pleasant.', b07='Low, disgusted.', b08='Quietly, quickly, out of the corner of his mouth.', b09='Loud and cheerful.', b10='Confused, annoyed.',
           b11='Calm.', b12='Cheerful, automatic.', b13='Whining.', b14='Calm, polite.', b15='Relieved.', b16='Calm, polite.', d01='Loud, stupid, proud.', d02='Friendly.', d03='Quiet, touched, embarrassed.', d04='Friendly.', d05='Routine, like reading a form.',
           d06='Yelling, outraged.', d07='Plain.', d08='Reading a list aloud, routine.', d09='Reading a list aloud, routine.', d10='Reading a list aloud, routine.', d11='Quick, ashamed.', d12='Reading a list aloud, routine.', d13='Defensive.', d14='Reading a list aloud, routine.',
           d15='Bored.', d16='Reading, unimpressed.', d17='Reading a list aloud, routine.', d18='Loud, stupid, proud.', d19='Half asleep, on the phone.', d20='Yelling, self righteous.', d21='Disgusted.', d22='Offended, short.', d23='Whiny, hurt.', d24='Calling after somebody.',
           e01='Plain, fair.', e02='Bored.', e03='Relaxed, content.', e04='Annoyed, stressed.', e05='Bored.', e06='Annoyed.', e07='Bored.', e08='Straining, lying badly.', f01='Miserable, flat.', f02='Stupid, helpful.', f03='Annoyed.', f04='Slowly, as if to an idiot.',
           f05='Slowly remembering.', f06='Screaming at him, furious.', f07='Shrugging.', q01='Quick, casual.', q02='Tired.', q03='Casual.', q04='Resigned, tired.', q05='Confused.', q06='Flat.', q07='Quick, casual.', q08='Guessing.', q09='Extremely fast, one breath, flat, nerdy.',
           q10='Loud, stupid, proud.', q11='Serious.', q12='Fast, nerdy.', q13='Uneasy, quiet.', q14='Fast, nerdy.', q15='Plain, sincere.', q16='Fast, dismissive.', q17='Annoyed whisper.', q18='Mumbling.', q19='Stunned, plain.', q20='Unsure.', q21='Casual.', q22='Mumbling.',
           q23='Considering it.', q24='Suddenly worried.', q25='Yelling.', g01='Pleasant, dull.', g02='Yelling in pain.', g03='Muttering, desperate.', g04='Loud, stupid, cheerful.', g05='Reading aloud, slowing down.', g06='Mumbling.', h01='Quiet, flat.', h02='Yelling, outraged.',
           x01='Yelling, upset.', x02='Yelling.', x03='Screaming.', x04='Scolding.', x05='Bored.', x06='Bored.', x07='Bored.', x08='Cheering.', x09='Cheering.', x10='Cheering, stupid.', x11='Screaming in pain.', x12='Annoyed, yelling.')
