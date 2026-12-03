#!/usr/bin/env python3
"""Génère le site statique Pixel Postmortem (GitHub Pages).

Entrées : data/videos.json (vidéos publiées, extraites de la base du pipeline)
et img/v/jobN.jpg (une vignette par vidéo, tirée du master). Les fiches des
histoires (cause, résumé) sont écrites à la main ci-dessous, d'après les
descriptions publiées. Lancer : python3 build.py
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).parent
UPDATED = "December 3, 2026"

ACCOUNTS = [
    ("YouTube", "https://www.youtube.com/@pixelpostmortemsims", "@pixelpostmortemsims"),
    ("TikTok", "https://www.tiktok.com/@pixelpostmortem", "@pixelpostmortem"),
    ("Facebook", "https://www.facebook.com/people/Pixel-Postmortem/61596398863275/", "Pixel Postmortem"),
    ("X", "https://x.com/pixelpostmort", "@pixelpostmort"),
]

# Fiches des histoires : (sujet, période, cause, résumé). Faits repris des
# descriptions publiées avec chaque vidéo (scripts vérifiés avant rendu).
STORIES = {
    1: ("Sega Saturn", "1995", "Surprise launch",
        "At E3 1995 Sega announced the Saturn was already on sale, at $399. Retailers were left out, "
        "developers were blindsided, and Sony answered with a single price: $299."),
    3: ("Virtual Boy", "1995", "Eye strain",
        "Red on black, a table stand, a manual asking for breaks every 15 to 30 minutes and no play "
        "for children under 7. About 770,000 were sold."),
    4: ("Xbox 360 and the Red Ring of Death", "2005–2007", "Hardware failure",
        "Three red lights, a three-year warranty in 2007 and a charge of more than $1 billion. "
        "The apology may be what saved the console."),
    5: ("The Xbox One reveal", "2013", "Always-online DRM",
        "Always-online checks, limits on used games, $499 against $399. Microsoft reversed course "
        "nine days after Sony's E3 show."),
    10: ("Google Stadia", "2019–2023", "Shut down",
         "July 2022: “Stadia is not shutting down.” September 29, 2022: shutdown announced, games and "
         "hardware refunded. The servers went dark on January 18, 2023."),
    12: ("Atari and the NES", "1983", "Deal never signed",
         "A Donkey Kong demo on Coleco's Adam at CES in June 1983 stalled the deal. Then the crash "
         "buried it, and Nintendo launched the NES alone in October 1985."),
    18: ("The Nintendo PlayStation", "1991", "Broken partnership",
         "Chicago, June 1991: Sony shows a Super Nintendo that plays CDs. The next morning Nintendo "
         "announces Philips as its CD partner. Sony walks away and builds the PlayStation."),
    21: ("Wii U", "2012", "Confusing name",
         "Over 100 million Wiis, under 14 million Wii Us. In 2013 Nintendo's president admitted some "
         "buyers thought it was just a Wii with a new controller."),
    22: ("The memo that created Activision", "1979", "No credit, no royalties",
         "Four Atari programmers learned their games made up about 60% of cartridge sales. They asked "
         "for credit and royalties, left, and founded Activision on October 1, 1979."),
    23: ("Apple Pippin", "1996", "Price",
         "Designed by Apple, built by Bandai, sold for $599 the year the N64 and the PlayStation went "
         "for $199. Around 42,000 were sold."),
    24: ("Ouya", "2013–2019", "Shut down",
         "63,000 backers gave $8.6 million in a month for a $99 Android console. It reached stores on "
         "June 25, 2013 and shut down on June 25, 2019."),
    25: ("PlayStation 3 at $599", "2006", "Launch price",
         "Sony priced the PS3 at $599 against a $299 Xbox 360 and a $249 Wii, and lost money on every "
         "console. Years of price cuts later, it finished ahead of the Xbox 360 by most counts."),
    31: ("Game Boy vs Atari Lynx", "1989", "Price and batteries",
         "On paper the Lynx won: a backlit color screen, a 4,096-color palette, sprite scaling. Then "
         "came the price tag and the battery life."),
    33: ("Three consoles that cost more than a PS3", "Countdown", "Price",
         "The PS3's $599 felt outrageous in 2006. These three asked American buyers for more, years "
         "earlier. Number one is a LaserDisc player that wanted another $600 to play games."),
    34: ("Duke Nukem Forever", "1997–2011", "Development hell",
         "Announced in April 1997, released in June 2011 to a 54 on Metacritic. Engine switches, "
         "a slogan instead of a release date, and a team laid off in 2009."),
    35: ("Sega Dreamcast", "1999–2001", "Ran out of money",
         "9.9.99, $199 and what Sega called a record first day. Then price cuts, the PS2 with DVD "
         "playback, and on January 31, 2001 Sega stopped making consoles."),
    36: ("Final Fantasy VII leaves Nintendo", "1996", "Cartridges vs CDs",
         "Nintendo stayed with cartridges: instant loading, hard to copy. Square wanted CDs: ten times "
         "the space at a fraction of the cost. Final Fantasy VII went to PlayStation and sold over ten million."),
    37: ("Diablo III", "2012–2014", "Two risky bets",
         "Always online, even when playing alone, and an auction house where loot sold for real money. "
         "Blizzard shut one of them down for good in March 2014."),
}

SIM_KIND = {
    "race": "Marble race", "squares": "Bouncing squares", "niveaux": "Ring escape", "piano": "Music",
    "hourglass": "Hourglass", "merge": "Merge", "colorwar": "Color war", "shrink": "Shrinking ball",
    "laser": "Laser", "stringart": "String art", "agar": "Predator and prey", "sortrace": "Sorting race",
    "versus": "Versus", "duel": "Duel", "territory": "Territory", "plinko": "Plinko", "maze": "Maze",
    "pendulums": "Pendulum wave", "jailbreak": "Jailbreak",
}

PLATFORM_ORDER = ["youtube", "facebook", "x", "tiktok"]
PLATFORM_NAME = {"youtube": "YouTube", "facebook": "Facebook", "x": "X", "tiktok": "TikTok"}

NAV = [("index.html", "Home"), ("stories.html", "Stories"), ("simulations.html", "Simulations"),
       ("about.html", "About"), ("publisher.html", "Publisher app"),
       ("terms.html", "Terms of Service"), ("privacy.html", "Privacy Policy")]

e = html.escape


def watch_link(v):
    for p in PLATFORM_ORDER:
        if p in v["links"]:
            return v["links"][p]["url"], PLATFORM_NAME[p]
    return None, None


def fmt_date(iso):
    import datetime
    d = datetime.date.fromisoformat(iso[:10])
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def page(name, title, description, body):
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == name else ""}>{label}</a>' for href, label in NAV)
    accounts = "".join(f'<li><a href="{u}">{n}</a></li>' for n, u, _ in ACCOUNTS)
    full_title = "Pixel Postmortem" if name == "index.html" else f"{title} | Pixel Postmortem"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="icon" href="icon.png">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-head">
  <a class="brand" href="index.html"><img src="icon.png" alt="" width="40" height="40"><span>Pixel Postmortem</span></a>
  <nav aria-label="Main">{nav}</nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div>
    <p class="foot-brand">Pixel Postmortem</p>
    <p>Short videos about the games and consoles that didn't make it, and physics simulations set to public-domain music.</p>
  </div>
  <div>
    <p class="foot-title">Watch</p>
    <ul>{accounts}</ul>
  </div>
  <div>
    <p class="foot-title">Site</p>
    <ul><li><a href="about.html">About</a></li><li><a href="publisher.html">Publisher app</a></li>
    <li><a href="terms.html">Terms of Service</a></li><li><a href="privacy.html">Privacy Policy</a></li></ul>
  </div>
  <p class="copy">&copy; 2026 Pixel Postmortem. Updated {UPDATED}.</p>
</footer>
</body>
</html>
"""


def story_card(v, big=False):
    subject, period, cause, summary = STORIES[v["id"]]
    url, where = watch_link(v)
    title = v["title_fb"] or v["title_yt"]
    mins = f'{int(v["duration"] // 60)}:{int(v["duration"] % 60):02d}' if v.get("duration") else ""
    return f"""<article class="case{' case-big' if big else ''}">
  <a class="case-thumb" href="{url}"><img src="img/v/job{v['id']}.jpg" alt="Opening frame of the {e(subject)} video" loading="lazy" width="360" height="640"><span class="dur">{mins}</span></a>
  <div class="case-body">
    <p class="case-meta"><span class="case-subject">{e(subject)}</span> <span class="case-period">{e(period)}</span></p>
    <h3><a href="{url}">{e(title)}</a></h3>
    <p class="stamp">Cause of death: {e(cause[0].lower() + cause[1:])}</p>
    <p>{e(summary)}</p>
    <p class="watch"><a href="{url}">Watch on {where}</a> <span>Posted {fmt_date(v['date'])}</span></p>
  </div>
</article>"""


def sim_tile(v):
    url, _ = watch_link(v)
    raw = (v["title_fb"] or v["title_yt"] or "").replace(" #shorts", "")
    kind_key = v["topic"].split("(")[1].split(")")[0] if "(" in v["topic"] else ""
    kind = SIM_KIND.get(kind_key, kind_key.capitalize())
    music = v["topic"].split(":", 1)[1].strip() if ":" in v["topic"] else ""
    return f"""<li class="sim">
  <a href="{url}"><img src="img/v/job{v['id']}.jpg" alt="Frame from the {e(kind.lower())} simulation" loading="lazy" width="360" height="640">
  <span class="sim-kind">{e(kind)}</span><span class="sim-title">{e(raw)}</span></a>
  <span class="sim-music">{e(music)}</span>
</li>"""


def main():
    videos = json.loads((ROOT / "data/videos.json").read_text())
    stories = sorted([v for v in videos if v["format"] == "histoire" and v["id"] in STORIES],
                     key=lambda v: v["date"], reverse=True)
    sims = sorted([v for v in videos if v["format"] == "balle"], key=lambda v: v["date"], reverse=True)
    missing = [v["id"] for v in videos if v["format"] == "histoire" and v["id"] not in STORIES]
    if missing:
        print("histoires sans fiche (ignorées) :", missing)

    accounts_list = "".join(
        f'<li><a href="{u}"><span class="acc-name">{n}</span><span class="acc-handle">{e(h)}</span></a></li>'
        for n, u, h in ACCOUNTS)

    hero_strip = "".join(
        f'<a href="{watch_link(v)[0]}" class="strip-{i}"><img src="img/v/job{v["id"]}.jpg" alt="" width="360" height="640"></a>'
        for i, v in enumerate(stories[:3]))

    home = f"""<section class="hero">
  <div class="hero-text">
    <h1>Every console that failed left a paper trail. We read it.</h1>
    <p class="lead">Pixel Postmortem makes one-minute videos about the games, consoles and decisions that went wrong,
    from the Virtual Boy to Google Stadia, and physics simulations you can't stop watching.</p>
    <p class="hero-links"><a class="btn" href="stories.html">Read the case files</a><a class="btn btn-quiet" href="simulations.html">See the simulations</a></p>
  </div>
  <div class="hero-strip" aria-hidden="true">{hero_strip}</div>
</section>

<section class="block">
  <div class="block-head"><h2>Latest case files</h2><a href="stories.html">All {len(stories)} stories</a></div>
  <div class="cases">{''.join(story_card(v) for v in stories[:4])}</div>
</section>

<section class="block">
  <div class="block-head"><h2>Latest simulations</h2><a href="simulations.html">All {len(sims)} simulations</a></div>
  <ul class="sims">{''.join(sim_tile(v) for v in sims[:8])}</ul>
</section>

<section class="block where">
  <h2>Where to watch</h2>
  <p>New videos go out every day. Stories run about a minute; simulations 40 to 60 seconds.</p>
  <ul class="accounts">{accounts_list}</ul>
</section>
"""

    stories_page = f"""<section class="page-head">
  <h1>Case files</h1>
  <p class="lead">{len(stories)} short stories about video-game history, newest first. Each one names what went wrong,
  then shows the dates, prices and numbers behind it.</p>
</section>
<div class="cases cases-all">{''.join(story_card(v) for v in stories)}</div>
"""

    sims_page = f"""<section class="page-head">
  <h1>Simulations</h1>
  <p class="lead">{len(sims)} physics simulations: marble races, bouncing squares, pendulum waves, mazes. Every bounce
  plays the next note of a public-domain melody, so the music and the motion are the same thing.</p>
</section>
<ul class="sims sims-all">{''.join(sim_tile(v) for v in sims)}</ul>
"""

    about = f"""<section class="page-head">
  <h1>About Pixel Postmortem</h1>
  <p class="lead">An independent channel about video-game history and the decisions that sank consoles,
  games and companies. Started in November 2026.</p>
</section>
<div class="prose">
  <h2>What we make</h2>
  <p><strong>Stories</strong> are one-minute postmortems: one console, game or deal, the moment it went wrong,
  and the numbers that prove it. Recent subjects include the <a href="stories.html">Sega Dreamcast, the Apple Pippin,
  the Ouya and the Xbox One reveal</a>.</p>
  <p><strong>Simulations</strong> are short physics videos generated by code: marble races, bouncing squares,
  mazes and pendulum waves. Each collision plays the next note of a public-domain piece, such as Pachelbel's
  Canon or Eine kleine Nachtmusik.</p>

  <h2>How the videos are made</h2>
  <ul>
    <li>Every story starts as a written script. Dates, prices and sales figures are checked against published
    sources before the video is rendered, and a video is not published until it has been reviewed.</li>
    <li>The narration uses a synthetic text-to-speech voice. Videos are labeled as AI-generated where the
    platform offers that label.</li>
    <li>Background footage in the stories is Minecraft parkour gameplay by GameplaysForFree, used under the
    Creative Commons Attribution 4.0 license. Photos come from Wikimedia Commons under free licenses and are
    credited in each video's description.</li>
    <li>Simulations, music transcriptions, subtitles and on-screen graphics are produced by our own software.</li>
  </ul>

  <h2>Corrections</h2>
  <p>If you spot a wrong date or number, leave a comment under the video with your source. We read every comment
  and fix the description when we got something wrong.</p>

  <h2>Contact</h2>
  <p>Send us a message on any of our accounts:</p>
  <ul class="accounts">{accounts_list}</ul>
</div>
"""

    publisher = """<section class="page-head">
  <h1>Pixel Postmortem Publisher</h1>
  <p class="lead">The software that renders Pixel Postmortem videos and publishes them to the channel's own accounts
  through official platform APIs.</p>
</section>
<div class="prose">
  <h2>What it does</h2>
  <ol>
    <li><strong>Produce.</strong> A fact-checked script becomes a vertical 1080&times;1920 video with narration,
    subtitles and archive images, rendered on our own server.</li>
    <li><strong>Review.</strong> The operator watches the finished video and approves it.</li>
    <li><strong>Publish.</strong> The approved video is published to the channel's accounts (YouTube, Facebook, X,
    and TikTok) using each platform's official API, or uploaded by hand where no API access is granted.</li>
  </ol>

  <h2>TikTok integration</h2>
  <p>The app uses <strong>Login Kit</strong> and the <strong>Content Posting API</strong> with the
  <code>user.info.basic</code>, <code>video.upload</code> and <code>video.publish</code> scopes, only for the
  channel's own TikTok account (@pixelpostmortem):</p>
  <ul>
    <li>The account owner signs in with TikTok and authorizes the app (OAuth 2.0 with PKCE).</li>
    <li>Before each post, the app queries the latest creator info and shows a confirmation screen with the creator's
    nickname, the caption, the AI-generated content label, a privacy level chosen manually among the options
    returned by TikTok (no default), the comment, duet and stitch settings (off by default), the commercial
    content disclosure and the Music Usage Confirmation consent.</li>
    <li>Nothing is uploaded until the operator explicitly confirms. Videos can also be sent to the TikTok inbox as
    drafts, to be finished and posted from the TikTok app.</li>
  </ul>

  <h2>Who can use it</h2>
  <p>Pixel Postmortem Publisher is operated by the Pixel Postmortem team for the Pixel Postmortem accounts. It has
  no public sign-up and does not access any other user's data. See the <a href="terms.html">Terms of Service</a>
  and the <a href="privacy.html">Privacy Policy</a>.</p>
</div>
"""

    terms = """<section class="page-head">
  <h1>Terms of Service</h1>
  <p class="lead">Last updated: December 3, 2026</p>
</section>
<div class="prose">
  <h2>1. The service</h2>
  <p>This website and Pixel Postmortem Publisher (the "App") are operated by the Pixel Postmortem team (the
  "Operator"). The website presents the channel's videos. The App renders short videos and publishes them to the
  Pixel Postmortem channel's own accounts on TikTok, YouTube, Facebook and X through the platforms' official APIs.</p>

  <h2>2. Who may use the App</h2>
  <p>The App is used only by the Operator, to manage the Operator's own channel accounts. There is no public
  sign-up and no third-party user accounts. By connecting a TikTok account to the App, the account owner confirms
  that they own or are authorized to manage that account.</p>

  <h2>3. Platform terms</h2>
  <p>Use of the App with TikTok is subject to TikTok's
  <a href="https://www.tiktok.com/legal/terms-of-service">Terms of Service</a>,
  <a href="https://www.tiktok.com/community-guidelines">Community Guidelines</a> and
  <a href="https://www.tiktok.com/legal/page/global/music-usage-confirmation/en">Music Usage Confirmation</a>,
  and, for commercial content, TikTok's
  <a href="https://www.tiktok.com/legal/page/global/bc-policy/en">Branded Content Policy</a>.
  Every post is reviewed and explicitly confirmed by the account owner before it is sent to TikTok.</p>

  <h2>4. Content</h2>
  <p>The Operator is responsible for the videos it publishes, including captions, privacy settings, interaction
  settings, commercial content disclosure and the AI-generated content label. The App does not publish anything
  without the account owner's confirmation. Third-party footage and photos are used under the licenses credited in
  each video's description.</p>

  <h2>5. Availability and changes</h2>
  <p>The website and the App are provided "as is", without warranty of any kind. The Operator may change, suspend
  or stop them at any time, and may update these Terms; the date above shows the latest version.</p>

  <h2>6. Revoking access</h2>
  <p>The account owner can revoke the App's access at any time from the TikTok app
  (Settings and privacy &rarr; Security &rarr; Manage app permissions). Stored tokens are then deleted
  (see the <a href="privacy.html">Privacy Policy</a>).</p>

  <h2>7. Contact</h2>
  <p>Contact us through any of the accounts listed on the <a href="about.html">About</a> page.</p>
</div>
"""

    privacy = """<section class="page-head">
  <h1>Privacy Policy</h1>
  <p class="lead">Last updated: December 3, 2026</p>
</section>
<div class="prose">
  <h2>1. Summary</h2>
  <p>This website has no accounts, no cookies, no analytics and no ads, and loads nothing from other sites.
  Pixel Postmortem Publisher (the "App") is used by the Pixel Postmortem team (the "Operator") to publish its own
  videos to its own accounts on TikTok, YouTube, Facebook and X. It has no public users, collects no data about
  viewers or other users, shows no ads and sells no data.</p>

  <h2>2. This website</h2>
  <p>The site is a set of static pages hosted on GitHub Pages. GitHub may log technical data such as IP addresses
  to operate and secure its service; see the
  <a href="https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement">GitHub Privacy Statement</a>.
  The Operator does not receive or store any visitor data.</p>

  <h2>3. Data the App handles</h2>
  <ul>
    <li><strong>OAuth tokens</strong> (access and refresh tokens) issued by each platform when the account owner
    authorizes the App. They are stored in a private file readable only by the Operator on the Operator's own
    server, and are used only to call that platform's APIs on behalf of the channel's account.</li>
    <li><strong>Basic account information</strong> (on TikTok, <code>user.info.basic</code>: display name, username,
    avatar) and <strong>creator posting settings</strong> returned by TikTok (available privacy levels, interaction
    settings, maximum video duration). They are displayed on the confirmation screen before posting and are not
    stored beyond what is needed for that screen.</li>
    <li><strong>Publishing records</strong>: the post identifier, status and public view counts returned by each
    platform for the Operator's own videos, kept in the Operator's local database to track its own uploads.</li>
    <li><strong>The videos and captions</strong> that the Operator itself produces and chooses to publish.</li>
  </ul>

  <h2>4. How the data is used</h2>
  <p>Only to authenticate the account owner, display which account will receive the post, upload and publish the
  Operator's videos, and check their status. The data is not used for profiling, advertising or any other purpose.</p>

  <h2>5. Sharing</h2>
  <p>Data is sent only to the platform it belongs to (for example, TikTok's APIs for TikTok data). It is not sold,
  rented or shared with any third party.</p>

  <h2>6. Retention and deletion</h2>
  <p>Tokens are kept while the App is authorized. When the account owner revokes access (on TikTok: Settings and
  privacy &rarr; Security &rarr; Manage app permissions) or stops using the App, the Operator deletes the stored
  tokens. Publishing records are kept as long as the Operator keeps the related videos.</p>

  <h2>7. Security</h2>
  <p>Secrets are stored outside the source code, with file permissions restricted to the Operator, on a server
  reachable only through an encrypted connection. All API calls use HTTPS.</p>

  <h2>8. Children</h2>
  <p>The website and the App are not directed to children and do not knowingly process children's data.</p>

  <h2>9. Changes and contact</h2>
  <p>This policy may be updated; the date above shows the latest version. Questions: contact us through any of the
  accounts listed on the <a href="about.html">About</a> page.</p>
</div>
"""

    pages = {
        "index.html": ("Home", "Pixel Postmortem: one-minute videos about failed consoles, cancelled games and the "
                       "decisions behind them, plus physics simulations set to public-domain music.", home),
        "stories.html": ("Case files", "Every Pixel Postmortem story: Virtual Boy, Dreamcast, Stadia, Ouya, the "
                         "Nintendo PlayStation and more.", stories_page),
        "simulations.html": ("Simulations", "Marble races, bouncing squares, mazes and pendulum waves, each bounce "
                             "playing a public-domain melody.", sims_page),
        "about.html": ("About", "Who makes Pixel Postmortem, how the videos are made, and how to reach us.", about),
        "publisher.html": ("Publisher app", "Pixel Postmortem Publisher, the tool that publishes the channel's "
                           "videos to its own accounts.", publisher),
        "terms.html": ("Terms of Service", "Terms of Service for the Pixel Postmortem website and Publisher app.", terms),
        "privacy.html": ("Privacy Policy", "Privacy Policy for the Pixel Postmortem website and Publisher app.", privacy),
    }
    for name, (title, desc, body) in pages.items():
        (ROOT / name).write_text(page(name, title, desc, body))
    print(f"{len(pages)} pages, {len(stories)} histoires, {len(sims)} simulations")


if __name__ == "__main__":
    main()
