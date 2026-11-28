import glob, json
words=sorted([w for p in sorted(glob.glob("tx/chunk_*.json")) for s in json.load(open(p))["segments"] for w in s["words"]], key=lambda w:w["s"])
raw = [
 ("52hr_ending_meltdown",   18789, 18828),
 ("what_was_that_52_hours", 18845, 18884),
 ("we_get_our_kid_back",    12482, 12516),
 ("51_hours_bad_ending",    14937, 14975),
 ("chapter_one_guy",        3098, 3136),
 ("my_brother_too_young",   6196, 6233),
 ("deleted_the_save",       19911, 19950),
 ("what_the_hell_happened", 559, 597),
 ("baby_is_coming",         6444, 6483),
 ("thought_it_was_the_end", 3474, 3503),
 ("dying_in_agony_rant",    7130, 7167),
 ("about_to_cry",           2742, 2772),
 ("mattia_jumps",           6598, 6637),
 ("can_you_hear_me_chat",   7457, 7496),
 ("this_is_it_chat",        3619, 3646),
 ("ban_the_word_sleep",     8543, 8582),
 ("trailer_song_drops",     686, 714),
]
out=[]
for r,(slug,a,b) in enumerate(raw,1):
    # don't start/end inside a word
    a0, b0 = a, b
    for w in words:
        if w["e"]-w["s"] > 2: continue
        if w["s"] < a0 < w["e"]: a = w["s"]-0.15
        if w["s"] < b0 < w["e"]: b = w["e"]+0.15
    a=round(a-0.2,2); b=round(b+0.3,2)
    d=b-a
    assert 15<=d<=40.5, (slug,d)
    out.append(dict(rank=r,slug=slug,start=a,end=min(b,a+40)))
json.dump(out,open("clips.json","w"),indent=1)
for c in out: print(c["rank"],c["slug"],c["start"],c["end"],round(c["end"]-c["start"],1))
