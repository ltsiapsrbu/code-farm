"""percakapan_en.py - English dialogue scripts for Nayla (1), Letisia (2), and Polin (3).
Same structure as percakapan.py (Indonesian version)."""
from percakapan import NAMA, lain, susun  # noqa: F401  (dipakai bersama)

INTRO = [
    [(3, "senang", "Heyyy! Welcome to Code Farm! I'm Polin, the resident troublemaker."),
     (1, "normal", "Ahem. I'm Nayla. Here, every farm job is done with Python code, not by clicking buttons."),
     (2, "senang", "And I'm Letisia! Our goal: collect {target} so {pemilik} can buy {impian}."),
     (1, "senang", "That dream is mine, so please help me out. The three of us will be with you all the way."),
     (3, "tawa", "Don't worry, there are practice missions before you get to farm freely."),
     (1, "normal", "In this level you only fill in the blanks (___) in the code. Take it slow."),
     (2, "clue", "If you get stuck, click one of us for a hint. We each have a daily limit, so use them wisely!"),
     (3, "senang", "You can also click a plot on the map to put its number into your code. Happy farming!")],
    [(2, "senang", "Level 2! Now it's my turn to have a dream: {impian}. It costs {target}!"),
     (3, "kaget", "Whoa, that's a lot. We'll need a bigger farm."),
     (1, "normal", "There are now 5 plots plus cow and sheep barns. But careful, crops wilt if they go 3 days without water."),
     (2, "mikir", "And this time there are no blanks. You write the code yourself from scratch."),
     (3, "tawa", "Relax, the three of us will pop up whenever you need us."),
     (1, "clue", "Remember, click one of us when you need a hint.")],
    [(3, "senang", "Final level! Finally it's my turn to have a dream: {impian}, and it costs {target}!"),
     (2, "kesal", "Watch out, lots of bugs are hiding in the code. Your job now is to fix them, not write them."),
     (1, "mikir", "There are 8 plots, a chicken barn, and crops wilt in 2 days without water. Be careful."),
     (3, "tawa", "If you see a red error message, don't panic. It's not an enemy, it's a clue."),
     (2, "normal", "Read the line slowly. And we can always give you a hint.")],
]
SELAMAT_DATANG = [
    [(1, "senang", "Welcome back! Your progress is safe, just carry on."), (3, "tawa", "We missed you, you know.")],
    [(2, "senang", "Oh, you're back! Let's keep collecting that money."), (1, "normal", "Take it easy.")],
]
AKHIR = [
    [(1, "senang", "We did it! {target} collected, I can buy my {impian}!"),
     (3, "tawa", "A farm is still a farm, but you're pretty good too."),
     (2, "senang", "Now level 2: you write the code yourself, no more blanks."),
     (1, "clue", "Get ready.")],
    [(2, "senang", "My {impian} is bought! Thank you so much!"),
     (1, "senang", "Great, your code is getting tidier."),
     (3, "kaget", "But level 3 is different. The code is already broken, your job is to fix the bugs."),
     (2, "tawa", "Good luck!")],
    [(3, "senang", "My {impian}! Finally bought! Thank you so much!"),
     (2, "tawa", "You can now open land, plant, tend, raise animals, and sell using Python."),
     (1, "senang", "We're proud of you. See you on the next farm!"),
     (3, "tawa", "The farm stays open, play freely anytime.")],
]
REAKSI_MISI = [
    [(1, "normal", "Mission {no}: {judul}."), (3, "senang", "Looks fun. Good luck!")],
    [(2, "senang", "New mission: {judul}!"), (1, "mikir", "Read the description first, don't rush.")],
    [(3, "normal", "Mission {no}, {judul}. Easy... maybe."), (2, "kesal", "Polin, stop scaring them.")],
]
SUKSES = [
    [(1, "senang", "It worked! Your code ran correctly."), (3, "tawa", "Nice! The bonus is in your pocket.")],
    [(2, "senang", "Great, the result is right!"), (1, "senang", "Your code is neat, too.")],
    [(3, "senang", "Cha-ching! Bonus incoming."), (2, "tawa", "See, I knew you could.")],
    [(1, "tawa", "One more mission done."), (3, "senang", "I got goosebumps, that was so good.")],
]
GAGAL_GOAL = [
    [(2, "mikir", "The code ran, but the mission isn't complete yet."), (1, "normal", "{gagal}"),
     (3, "clue", "Read the mission description again, maybe you missed something.")],
    [(1, "mikir", "Hmm, not quite. {gagal}"), (3, "normal", "Check the order of your steps again.")],
]
ERROR = {
    "SyntaxError": [[(1, "mikir", "That's a SyntaxError on line {baris}. Something is written wrong, it's not a logic mistake."),
                     (3, "kaget", "Usually a missing colon (:), quotation mark, or bracket."),
                     (1, "clue", "Check the red line in the editor.")]],
    "Kosong": [[(2, "kesal", "There's still a blank ___! Fill it in before running."),
                (3, "tawa", "The code isn't finished and you already want to run it, so eager.")]],
    "NameError": [[(2, "mikir", "NameError: a name hasn't been defined. Maybe a typo?"),
                   (1, "normal", "Python treats upper and lower case as different, you know.")]],
    "IndexError": [[(3, "kaget", "IndexError! You asked for a list item that doesn't exist."),
                    (2, "mikir", "Remember, indexes start at 0. A list of 3 means indexes 0 to 2."),
                    (3, "tawa", "That's a classic bug, everybody gets caught by it.")]],
    "Aturan Game": [[(2, "mikir", "The code ran, but it broke a farm rule."),
                     (1, "normal", "{pesan}"),
                     (3, "senang", "That's okay, it's part of learning!")]],
    "TypeError": [[(2, "kaget", "TypeError! The wrong type of data."),
                   (1, "mikir", "{pesan} Check: is what you passed a number or text?")]],
    "WaktuHabis": [[(3, "kaget", "Hey, the program never finishes! Is there an endless loop?"),
                    (1, "mikir", "Make sure your while or for has a clear limit.")]],
    "umum": [[(1, "mikir", "Hmm, there's an error: {pesan}"), (3, "normal", "Read line {baris} slowly, you'll find it.")]],
}
TAWARAN_CLUE = [(3, "kaget", "Wow, that's {n} failed tries already."), (1, "normal", "Want a hint, or try again on your own first?")]

CHAT = [
    [(3, "tawa", "Do you know why cows never fall behind the times?"), (2, "mikir", "Why?"),
     (3, "senang", "Because they always keep their milk updated!"), (2, "kesal", "That was so lame."), (1, "tawa", "Hehe, it was okay.")],
    [(1, "normal", "Did you know the name Python comes from a comedy show, not from the snake?"),
     (3, "kaget", "Seriously? I always thought it was from a real snake!"), (2, "senang", "Nice fact. Still, watch out for the bugs.")],
    [(2, "normal", "I love watching the crops grow."), (1, "senang", "Me too. Especially when the harvest is big."),
     (3, "mikir", "I just like the selling part, hehe."), (2, "tawa", "Typical!")],
    [(1, "mikir", "Tip: if your code gets long, split it into functions with def."), (3, "normal", "So it stays tidy and doesn't repeat itself."),
     (2, "senang", "Right! Like tend() in level 3.")],
    [(3, "kaget", "Last night I dreamt a bug the size of a buffalo was chasing me."), (2, "tawa", "No wonder you're good at debugging."),
     (1, "tawa", "I hope that bug didn't follow you here.")],
    [(2, "mikir", "I think for is the most useful command for farming."), (1, "normal", "Right, one command can water every plot."),
     (3, "senang", "I prefer while, it's more dramatic.")],
    [(3, "senang", "When will we finally afford {impian}..."), (2, "normal", "Be patient. The target is {target}, and you have {uang} now."),
     (1, "senang", "Little by little, it adds up.")],
    [(2, "kesal", "Polin, did you tell the cow to read code yesterday?"), (3, "tawa", "She kept staring at my screen."),
     (1, "normal", "Enough, enough. Back to farming.")],
    [(1, "normal", "Which crop do you all think earns the most?"), (3, "mikir", "The fast ones, obviously."),
     (2, "clue", "Calculate profit per day first, then choose. That's what Python is for!")],
]
TIPS = [
    (1, "mikir", "Tip: fertilize(plot) makes the harvest 1.5 times bigger. Worth it, right?"),
    (2, "clue", "Tip: use plot_list() so you don't have to write every plot by hand."),
    (3, "tawa", "Tip: the Functions button in the code panel inserts example commands, you know."),
    (1, "normal", "Tip: crops only grow on days they are watered. Don't forget to water!"),
    (2, "mikir", "Tip: get_plot_status(p) can be used in an if, for example when the status is 'ready'."),
    (3, "senang", "Tip: click a plot on the map and its number goes straight into the editor."),
    (1, "clue", "Tip: the x2 and x3 buttons at the top right speed up the animation."),
]
REAKSI_TIP = [(2, "senang", "That's right!"), (3, "tawa", "Write it down, write it down!"), (1, "senang", "Hope that helps."), (2, "tawa", "You can do it.")]

PEMICU = {
    "siap": [(1, "senang", "Look, some crops are ready to harvest!"), (3, "clue", "Call harvest() before I eat them myself.")],
    "layu": [(2, "kaget", "Some crops wilted! You must have forgotten to water them."),
             (1, "mikir", "Water every day with a for loop so every plot gets its turn.")],
    "uang25": [(3, "senang", "A quarter of the way! Only {uang} out of {target}."), (2, "senang", "Keep it up!")],
    "uang50": [(1, "senang", "We're halfway to the {impian}!"), (3, "tawa", "I can already picture riding it...")],
    "uang75": [(2, "senang", "Almost there, {uang} out of {target}!"), (1, "normal", "Don't slack off now.")],
    "kandang": [(3, "senang", "A new barn! I'm going to name all the animals."),
                (1, "tawa", "Don't forget to feed them every day.")],
    "jual": [(3, "senang", "Cha-ching! Money's coming in."), (2, "tawa", "The market is busy today.")],
    "pupuk": [(1, "senang", "Fertilizer makes the harvest 1.5 times bigger. Nice!"), (2, "normal", "But do the math first, it costs money too.")],
}


def baris_clue(h, teks, sisa, rng):
    """Dialogue when host h gives a hint."""
    if h == 1:
        awal = [(1, "mikir", rng.choice(["Hmm... think about this one.", "Take it slowly, here's a gentle nudge from me."]))]
    elif h == 2:
        awal = [(2, "clue", rng.choice(["Okay, I'll make it clearer.", "Listen closely, these are the steps."]))]
    else:
        awal = [(3, "tawa", rng.choice(["Here, I'll give you almost the answer.", "Psst, don't tell the others."]))]
    lines = susun(awal)
    lines.append(dict(host=h, eks="clue", teks="Hint: " + teks, pilihan=None))
    o = lain(h, rng)
    reaksi = {1: [(2, "kesal", "Hmm, that's almost the answer. Let them think a little!"), (3, "tawa", "Thinking is exercise for the brain.")],
              2: [(1, "senang", "A nice explanation."), (3, "senang", "If you're still confused, I can help.")],
              3: [(2, "kesal", "Polin! Don't spoil the answer right away."), (1, "tawa", "Oh well, at least it helped.")]}[h]
    lines += susun([reaksi[0] if o == reaksi[0][0] else reaksi[1]])
    if sisa == 0:
        lines += susun([(h, "kaget", "That was my last hint for today.")])
    return lines


def baris_clue_habis(h, rng):
    o = lain(h, rng)
    return susun([(h, "kaget", "Oh no, I've used up my hints for today."),
                  (o, "senang", rng.choice(["Ask me instead, then!", "I still have some left, come here."]))])


def baris_menu_host(h):
    sapa = {1: "Is there anything I can help with?", 2: "Hi! Need something?", 3: "Yo! What's up?"}[h]
    return susun([(h, "senang", sapa)])
