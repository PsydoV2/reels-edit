# Reels Edit

32 video editing styles for [Claude Code](https://claude.com/claude-code). Each one is a skill: you give Claude your footage or an idea, name a style, and it plans, builds and renders the edit in code. No editing app.

There are styles for talking to camera, podcast clips, faceless explainers and long YouTube videos.

> **This is a fork of [ryansimmpson/reels-edit](https://github.com/ryansimmpson/reels-edit) that also runs on Windows, WSL and Linux.** The original is made for the Mac. All the styles are Ryan Simmpson's work; this fork makes them run on other computers.

**What this fork adds**

- **[Windows, native](#windows-native):** an installer for Git Bash and a file you double-click to start.
- **[Windows with WSL](#windows-with-wsl)** and **[Linux](#linux):** a guide from the first step to the finished video, with help for common errors.
- **Open models in place of Apple's:** cutouts, face detection, voice clean-up, text recognition and word timings work without a Mac.
- **Automatic tests** on Windows and Ubuntu ([what they cover](#tests)).

## Install

Pick the way that fits your computer:

| Your computer | Way | In short |
|---|---|---|
| Mac | [Mac](#mac) | What the styles were made on |
| Windows 10 or 11 | [Windows, native](#windows-native) | Everything runs in Windows itself. The quickest way to start |
| Windows 10 or 11 | [Windows with WSL](#windows-with-wsl) | A small Ubuntu Linux inside Windows. More to set up, and closest to how the skills were written |
| Linux | [Linux](#linux) | Ubuntu 24.04 or newer |

All 32 styles install on each of them. On Windows, start with the native way. If a style gives you trouble there, WSL is the second option, and the two can sit side by side: each has its own folders.

### Mac

You need [Claude Code](https://claude.com/claude-code), [Node 22 or newer](https://nodejs.org), `ffmpeg`, `uv` and the Xcode command line tools.

```bash
xcode-select --install
```

```bash
brew install ffmpeg node uv
```

Then:

```bash
git clone https://github.com/PsydoV2/reels-edit
```

```bash
cd reels-edit && ./install.sh
```

That copies the skills into `~/.claude/skills`, sets up a Python environment in `~/.cache/reels-edit`, and installs the skills for [HyperFrames](https://hyperframes.heygen.com), the renderer the styles use.

### Windows, native

**1. Install the programs.** Open PowerShell (press the Windows key, type `powershell`, press Enter) and paste these one after another. Say yes when Windows asks.

```powershell
winget install --id Git.Git -e
```

```powershell
winget install --id OpenJS.NodeJS.LTS -e
```

```powershell
winget install --id Gyan.FFmpeg -e
```

```powershell
winget install --id astral-sh.uv -e
```

```powershell
winget install --id UB-Mannheim.TesseractOCR -e
```

```powershell
irm https://claude.ai/install.ps1 | iex
```

**2. Install the styles.** Close PowerShell. Open **Git Bash** from the Start menu (it came with Git; the newly installed programs are only found in a window opened afterwards) and paste:

```bash
git clone https://github.com/PsydoV2/reels-edit
```

```bash
cd reels-edit && ./install.sh
```

The first run fills about 2.5 GB of disk and takes a few minutes. If it says that something is missing, run the command it names, open a new Git Bash window and run `./install.sh` again. It is done when it says `Ready`.

**3. Start.** Open the folder `C:\Users\YOU\reels` in Explorer and double-click **Start Claude Code**. The first time, Claude Code asks you to log in. Then ask for an edit:

> Edit C:/Users/YOU/Videos/clip.mp4 in the giant-text-behind-head style

Your projects and finished videos are in that same `reels` folder.

**Always use that start file for these styles.** Claude Code on Windows prefers PowerShell, but the skills are written for Bash. The file starts it with Git Bash and the right paths. It only affects the window it opens, and you can read it in a text editor. The installer changes no Windows setting.

### Windows with WSL

**What WSL is.** The Windows Subsystem for Linux runs a real Ubuntu Linux inside Windows, without a second computer or a restart to switch. You use it through a terminal window. It has its own files, its own programs and its own user, so Claude Code, Node and ffmpeg have to be installed **inside Ubuntu**, even if you already have them in Windows.

There are two kinds of terminal in this guide. Watch which one a command belongs to:

| Window | The line starts with | For |
|---|---|---|
| PowerShell | `PS C:\Users\you>` | installing and managing WSL |
| Ubuntu | `you@pc:~$` | everything else |

**1. Check your PC.** You need Windows 11, or Windows 10 version 2004 or newer (press Windows + R and type `winver`), at least 16 GB of memory and about 15 GB of free space.

**2. Install Ubuntu.** Right-click the Start button, choose **Terminal (Admin)** or **PowerShell (Admin)**, and paste:

```powershell
wsl --install -d Ubuntu-24.04
```

Restart the PC when it is done. Use exactly this version: older ones have an ffmpeg that is too old.

**3. Make your Linux user.** Ubuntu opens by itself after the restart. If not, open **Ubuntu 24.04** from the Start menu. It asks for a user name (small letters, no spaces) and a password. **While you type the password nothing appears on screen. That is normal.** Remember it: it is what `sudo` asks for later. It has nothing to do with your Windows password.

**4. Install the programs.** Paste these into the Ubuntu window one after another (right-click pastes):

```bash
sudo apt update && sudo apt install -y git curl unzip ffmpeg
```

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
```

Close the Ubuntu window and open a new one, so that it finds the new programs. Then:

```bash
nvm install 22
```

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**5. Install the styles.**

```bash
cd ~ && git clone https://github.com/PsydoV2/reels-edit
```

```bash
cd ~/reels-edit && ./install.sh
```

The installer names any package that is missing, as a finished `sudo apt install ...` line. Paste that line, then run `./install.sh` again. It is done when it says `Ready`.

**6. Bring in a clip and start.** `~` is your Linux home folder. Your Windows drive `C:` is at `/mnt/c`, so `C:\Users\YOU\Videos\clip.mp4` is `/mnt/c/Users/YOU/Videos/clip.mp4`. Copy clips over first, because reading from `/mnt/c` is slow:

```bash
mkdir -p ~/reels && cp "/mnt/c/Users/YOU/Videos/clip.mp4" ~/reels/
```

```bash
cd ~/reels && claude
```

> Edit ~/reels/clip.mp4 in the giant-text-behind-head style

**7. Get the finished video.** In Windows Explorer, click **Linux** at the bottom of the left side, then `Ubuntu-24.04`, `home`, your user name, `reels`. Or open the folder straight from Ubuntu:

```bash
explorer.exe "$(wslpath -w ~/reels)"
```

You can drag files in and out there like in any folder.

**Next time** you only open Ubuntu from the Start menu and run `cd ~/reels && claude`.

<details>
<summary><b>If WSL gives you trouble</b></summary>

| What you see | What to do |
|---|---|
| `wsl` is not recognised, or it only prints help | Run Windows Update and restart. If it prints help, try `wsl --update` first |
| Error `0x80370102`, or "virtualization is not enabled" | Turn on virtualisation in the PC's BIOS or UEFI. It is called Intel VT-x, Intel Virtualization Technology, AMD-V or SVM Mode |
| Error `0x80370114`, or a required feature is not installed | Search for "Turn Windows features on or off", tick **Virtual Machine Platform** and **Windows Subsystem for Linux**, restart |
| `wsl -l -v` shows version 1 | `wsl --set-version Ubuntu-24.04 2` in PowerShell |
| Forgot the Linux password | In PowerShell: `wsl -d Ubuntu-24.04 -u root passwd YOUR-LINUX-NAME` |
| `claude`, `node` or `uv`: command not found | Close the window and open a new one. If it stays, the program was installed in Windows, not in Ubuntu: do step 4 again in the Ubuntu window |
| `which node` prints a path with `/mnt/c` | That is the Windows one. Run `nvm install 22` in Ubuntu and open a new window |
| `bad interpreter` or `$'\r': command not found` | The repo was cloned with Windows' Git. Delete that folder and clone it again inside Ubuntu (step 5) |
| Everything is very slow | The project is under `/mnt/c`. Keep it in `~/reels` |
| Rendering stops, or the message is just `Killed` | Not enough memory, see below |

**Memory.** WSL gets half of the PC's memory. For 4K clips give it more: press Windows + R, type `notepad %USERPROFILE%\.wslconfig`, press Enter, and save this (use a number that fits your PC and leaves Windows a few GB):

```
[wsl2]
memory=16GB
```

Then run this in PowerShell and open Ubuntu again:

```powershell
wsl --shutdown
```

**Remove it all.** This deletes Ubuntu **with every file in it**, so copy your videos out first: `wsl --unregister Ubuntu-24.04` in PowerShell.

</details>

### Linux

Ubuntu 24.04 or newer (on others, ffmpeg 5 or newer): the same as steps 4 and 5 of [Windows with WSL](#windows-with-wsl).

### Only some styles, and updates

Want only one or two styles? Name them. Anything they depend on comes along.

```bash
./install.sh giant-text-behind-head podcast-clip-styles
```

```bash
./install.sh --list
```

To update later, open the `reels-edit` folder in the same terminal you installed from (Git Bash, Ubuntu or the Mac's) and run:

```bash
git pull && ./install.sh
```

This replaces the installed copies, so keep your own changes somewhere else.

What is different from a Mac (cutouts, fonts, speed) is in [`skills/reels-shared/docs/linux.md`](skills/reels-shared/docs/linux.md).

## Use it

Start Claude Code (on native Windows with the start file in your `reels` folder) and say what you want in plain words. Name the style and the file:

> Edit ~/Movies/clip.mp4 in the giant-text-behind-head style

> Make a museum-poster-reel about how coffee got to Europe

> Turn ~/Movies/podcast.mp4 from 12:30 to 13:15 into a clip with podcast-clip-styles, the warm serif look

You can also type the skill's name as a command, like `/glass-ui-graphics`.

Claude will transcribe the clip, plan the scenes from what you say, build them, show you frames and render the final file. Projects go in `~/reels`. Set `REELS_HOME` to use another folder.

**Tips for a good result**
- For on-camera styles, start with a clip that is already cut: no retakes, no long pauses. A 4K file filmed wide (16:9) gives the most room to reframe.
- Leave some space above your head when you film. Most vertical styles put words there.
- Ask for a few still frames before the full render. Changes are much faster at that stage.
- Tell Claude your accent colour and font once at the start.

## The styles

### On camera, vertical (Reels, TikTok, Shorts)

| Skill | What it looks like |
|---|---|
| `split-screen-whiteboard` | You on the bottom half, a paper whiteboard on top that draws what you say |
| `black-stage-pop-out` | Graphics on a textured black stage, you in a window below with your head breaking out of the top |
| `numbered-list-overlay` | A numbered list builds above your head, one example card per item |
| `gradient-backdrop-explainer` | You cut out on a dark gradient, with simple diagrams and words behind you |
| `giant-text-behind-head` | One huge headline behind your head, twice, solid and outlined |
| `stacked-word-captions` | Tight stacks of bold white words above your head, with a slow constant zoom |
| `video-on-top-reaction` | Clips play on the top half while you talk underneath |
| `dark-spotlight-text` | You in a dark room with a soft spotlight and big quiet type |
| `glass-ui-graphics` | You in front of glass phones, tiles and orbs, one colour world per sentence |
| `big-word-app-cards` | One big word at a time with floating app cards |
| `scrapbook-collage` | Paper cutouts, tape and torn edges around you |
| `glowing-keywords` | Glowing words above your head and light trails that drop cards |
| `chrome-serif-text` | Large chrome serif words over a dark, filmic frame |
| `paper-pop-out` | You on a strip of warm paper with your head breaking out of the top |
| `demo-board-shorts` | You below, a clean board above that shows the steps of what you explain |
| `long-video-to-reels` | Finds the best moments in a long video and cuts them into captioned reels |

### Podcast clips

| Skill | What it looks like |
|---|---|
| `podcast-clip-styles` | Five looks for a clip of someone talking: warm serif, amber caps, cyan glow (wide), gold script and yellow caps (vertical) |

### Faceless

| Skill | What it looks like |
|---|---|
| `dreamy-landscape-explainer` | Soft dream landscapes with glass cards and a peach headline |
| `museum-poster-reel` | Old prints and museum objects moving through poster layouts |
| `paper-cutout-explainer` | Cut paper pictures on textured paper, told by a narrator |
| `clean-grey-explainer` | Light grey, calm, simple shapes and clear type |
| `product-launch-promo` | A fast launch video for an app or product |
| `feature-news-reel` | Explains a new feature with a rebuilt version of the screen |
| `faceless-broll-reel` | Your b-roll with bold list text on top |
| `narrated-motion-graphics` | A narrated motion graphics film from one idea |
| `saas-product-demo` | A software demo with a rebuilt interface and a moving cursor |

### YouTube, wide

| Skill | What it looks like |
|---|---|
| `youtube-split-captions` | Key words split on both sides of your head, chapter cards, screens in a window |
| `youtube-hook-intro` | A fast 20 to 40 second opening built from the best lines of the video |
| `flower-collage-intro` | A collage opening with flowers, paper and film burns |
| `youtube-full-edit` | A whole video: cuts, clean sound, animated figures over your footage |
| `youtube-broll-edit` | A whole video with clean cuts and b-roll cards |
| `youtube-simple-cuts` | A whole video with clean cuts and very little else |

Two helpers install by themselves when needed: `motion-toolkit` (the motion library) and `reels-shared` (transcripts, cutouts, safe-area check, picture maker, sounds).

## Pictures made for you (optional)

The styles can make their own pictures with an image model: cutouts, backgrounds and b-roll stills in the look of the style. Put one key in a file called `~/.config/reels-edit/.env`:

```
GEMINI_API_KEY=your-key
```

Get one from [Google AI Studio](https://aistudio.google.com/apikey). An [OpenAI key](https://platform.openai.com/api-keys) works too, as `OPENAI_API_KEY`. If Claude already has an image tool connected, it can use that instead.

Pictures cost money on your account, so Claude lists what it wants to make and asks first. Without a key, the styles use your own photos, free stock or drawings.

## Make it yours

- **Colours and fonts:** tell Claude, or change them at the top of the style's CSS. The default accent is orange.
- **Music and sounds:** the ones included were made in code and are plain on purpose. Swap in tracks you have a licence for. `reels-shared/SKILL.md` explains how.
- **Film burns:** also made in code. Real burn footage looks better. Drop yours in with the same file names.
- **Your own style:** copy a skill folder, rename it, and ask Claude to change the look. `docs/style.md` in most skills holds the rules.

## Good to know

- Styles that cut you out of your background use Apple Vision on a Mac and open models on Windows, WSL and Linux, so the edges differ a little.
- A 30 second reel with smooth motion can take several minutes or more to render.
- On Windows, WSL and Linux the cutout runs on the processor. Five styles (`chrome-serif-text`, `dark-spotlight-text`, `flower-collage-intro`, `glass-ui-graphics`, `scrapbook-collage`) also cut out things you hold, and that is slow: about 13 minutes for a 12 second clip on 4 cores. Tell Claude to "set `REELS_FG_MODEL=person`" to cut out only the person, which is about four times faster.
- Your footage stays on your computer while editing and rendering. Claude reads the transcript and still frames to do its work. If you use an image model, your picture prompts (and any reference picture you choose) go to that service.
- `podcast-clip-styles` and `video-on-top-reaction` work with other people's clips. Use only footage you have the right to use.
- `dreamy-landscape-explainer` can make new landscapes with [Blender](https://www.blender.org), which is free and optional.

## Remove it

Delete the folders you installed from `~/.claude/skills` (each has a file called `.installed-by-reels-edit` inside), then `~/.cache/reels-edit`. On native Windows, also delete `Start Claude Code.cmd` from your `reels` folder. If your user name has an umlaut or an accent, also delete `C:\ProgramData\reels-edit`.

## Tests

`tests/smoke.sh` runs the installed styles on a made-up talking clip. GitHub runs it on Windows and Ubuntu after each change to the code ([`test.yml`](.github/workflows/test.yml)). It covers every style except `demo-board-shorts`, which uses the same tools as `paper-pop-out`.

## Licence

The skills are [MIT](LICENSE). Bundled fonts and libraries keep their own licences, listed in [NOTICE.md](NOTICE.md). Product names and logos belong to their owners and are there only to show how a tool is named on screen.
