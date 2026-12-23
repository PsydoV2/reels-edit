# Writing the script

`script.txt`, in the run folder. 130-175 words, which the voice says in about 42-55 s (this style runs at about
3.2 words a second, with the pauses trimmed).

## Shape

The example (`examples/corner-app/script.txt`) follows this. Corner is an invented app, and its numbers are examples:

| | what it does | example |
|---|---|---|
| 1-2 | **The news**, in the first two seconds, and why the viewer should care now. No greeting. | Corner just opened its doors to businesses, and most of your competitors haven't noticed. |
| 3-4 | Name it exactly, and the one fact that matters (date, price). | It's called Businesses in Corner. It went live last Tuesday, and it's free. |
| 5-6 | The real number that makes it big. | One point two million people use Corner every week... |
| 7-11 | How to use it, step by step, each step a screen of the product. | Open Shop Desk in the sidebar and claim your business. |
| 12-15 | What you get from it, each a screen. | Then you see how often Corner mentions you... |
| 16-18 | One picture of it working for the viewer (a before and after, a you against them). | Picture someone asking Corner to compare you with a competitor. |
| 19-20 | One honest limit, then the line that lands. | Claiming won't buy you a higher ranking. It makes sure Corner gets your details right. |

No call to action at the end unless the user asks for one: the reel ends on the line that lands.

## Rules

- **One sentence or clause per line.** Each line becomes one or two headline phrases.
- **Every line is a screen.** If you can't say which product screen or state the card shows, rewrite the line.
- **Short spoken sentences**, one idea each, plain words a 12-year-old knows.
- **Numbers as words** ("one point two million", "March tenth"), so the voice and the speech recogniser agree.
  The headline can show digits with `[index, "", "10"]` if it reads better.
- **Acronyms**: put how to say them in `config.json` → `voice.say_as` ("FAQ": "F.A.Q.").
- **True.** Check the product's own site and help pages. Copy names exactly as written.
- **No filler or hype**: no "game-changer", "revolutionary", "unlock", "dive in", "let's", no em dashes, no
  rhetorical "What if I told you".

## title.txt and caption.txt

- `title.txt`: the news as a short title. It names the copy in `deliver_dir`, if you set one.
- `caption.txt`: the news, the steps worth saving as a short list, the honest line. At most three hashtags.
