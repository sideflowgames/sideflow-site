#!/usr/bin/env python3
"""Generate the per-game pages, the Indie Games hub, and the Home games grid.

Run from the repo root:  python3 tools/gen_games.py
It reads the shared head/CSS/nav/footer from indie-games/index.html, so edit the
GAMES data below (or the shared look in that file) and re-run.
"""
import os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://www.sideflowgames.com'
H = html.escape

# ----------------------------------------------------------------- game data
GAMES = [
 dict(slug='hang-on-goober', name='Hang On, Goober!', cls='g8', accent='#19F0FF', status='Out now', pill='live',
  hub='Baseball pinball where you ride the ball. Swing the bats, dodge the gloves, hang on.',
  tag='Baseball pinball. You ride the ball.',
  desc='Hang On, Goober! is a baseball pinball game from Sideflow Games where you ride the ball. Swing the bats, dodge the gloves and beat 32 ridiculous teams. Free in your browser on itch.io.',
  art=('banner.webp', 1600, 500, 'Goober, a screaming peanut in a red cap, riding a giant baseball through a packed neon ballpark'), share='share.jpg',
  video=('trailer.mp4', 'trailer-poster.jpg', 720, 1280, 'Hang On, Goober! gameplay trailer'),
  about=['Goober the peanut fell asleep on the game ball, and now he\u2019s stuck on it. The camera chases him around a neon ballpark while you swing two bats for flippers and lean the ball toward the targets.',
         'It\u2019s three innings with real baseball scoring: strikes, outs, runners on base and home runs over the wall. A whole game takes a few minutes.',
         'Every so often the whole park tips over. Lean against the slope, because runs count double until it\u2019s over.'],
  doing=['Swing the bats to launch Goober up the field','Hit targets for singles, doubles and triples, and stretch a hit before the throw comes in','Beat the glove in center field for a home run past the scoreboard','Steer clear of the gloves, or you\u2019re out','Win to face tougher teams, 32 in all, from the Lawn Chairs to the Squirrels'],
  extras=[('A few of the teams',['Soggy Waffles','Loud Uncles','Disco Crabs','Tax Men','Tall Toddlers'])],
  facts=[('Status','Out now'),('Engine','three.js, 3D'),('Play','Free in your browser on itch.io'),('Controls','Keyboard or touchscreen'),('Price','Free')],
  links=[('Play free on itch.io','https://sideflow.itch.io/hang-on-goober')], note='No peanuts were roasted. One was teased.'),
 dict(slug='rescue-rig', name='Rescue Rig', cls='g1', accent='#FF2BD6', status='Out now', pill='live',
  hub='An EMS incremental game built around basic life support, made by a working medic.',
  tag='An EMS incremental game, made by a working medic.',
  desc='Rescue Rig is an EMS incremental game from Sideflow Games. Run timed ambulance calls, work up from EMR to Paramedic, and play it free in your browser on itch.io.',
  about=['Every call is a timed ambulance run to the hospital, and you start with just ten seconds on the clock. Take calls, earn money and climb the certification ladder from EMR to Paramedic.',
         'Rescue Rig is built around basic life support, and it was made by someone who does this for a living.'],
  doing=['Run ambulances against the clock, starting with a 10-second trip',
         'Size up the scene for a quick reward on every call',
         'Jump into hands-on interventions: CPR to the beat, airway and oxygen, and Stop the Bleed',
         'Grow from one ambulance to stations, bigger fleets and hospital partnerships',
         'Spend what you earn on a skill tree of training, equipment, and stations and hospitals'],
  extras=[('Certification ladder', ['EMR','EMT','AEMT','Paramedic'])],
  facts=[('Status','Out now'),('Engine','Unity'),('Play','Browser or Windows download on itch.io'),('Price','Browser free, Windows download $2')],
  links=[('Play on itch.io','https://sideflow.itch.io/rescue-rig')],
  note='Rescue Rig is a game, not medical training.'),
 dict(slug='box-alarm', name='Box Alarm', cls='g2', accent='#C6FF3D', status='Out now', pill='live',
  hub='A firefighting incremental game where the fire sets the clock.',
  tag='A firefighting incremental game where the fire sets the clock.',
  desc='Box Alarm is a firefighting incremental game from Sideflow Games. Dispatch units, search the smoke, find the seat of the fire and rise from Probie to Battalion Chief.',
  about=['The fire sets the clock. It grows or shrinks with every choice you make, so the call is only as long as your decisions let it be.',
         'Box Alarm is out now on itch.io, free in your browser or as a Windows download.'],
  doing=['Dispatch the right units, then clear scene safety hazards before you attack',
         'Search through the smoke, find the seat of the fire and rescue victims',
         'Rarely, a Mayday: a firefighter is down and you have to reach them in the dark',
         'Climb the ranks and grow your apparatus',
         'Aimed at about four hours to reach the end'],
  extras=[('Your apparatus',['Engine','Squad','Quint','Ladder','Water Tender']),('Your career',['Probie','→','Battalion Chief'])],
  facts=[('Status','Out now'),('Engine','Unity'),('Play','Browser or Windows download on itch.io'),('Price','Browser free, Windows download $2'),('Mobile','Not playable on mobile')],
  links=[('Play on itch.io','https://sideflow.itch.io/box-alarm')],
  note='Box Alarm is a game, not firefighting training.'),
 dict(slug='gnome-rush', name='Gnome Rush', cls='g3', accent='#19F0FF', status='Out now', pill='live',
  hub='A gate-runner squad shooter where bathrobe dads defend the lawn from a garden gnome horde.',
  tag='Bathrobe dads versus the garden gnome horde.',
  desc='Gnome Rush is a gate-runner squad shooter from Sideflow Games. Bathrobe dads defend the lawn from a garden gnome horde. Play it on itch.io.',
  about=['A gate-runner squad shooter where bathrobe dads defend the lawn from a garden gnome horde. Absurd, loud and a little epic.'],
  doing=['Run through math gates to grow your squad of dads','Grab weapon pickups and hold the line against gnome hordes','Upgrade between runs and take on boss gnomes','Fight across a rotating neighborhood, from neon nights to storms'],
  extras=[],
  facts=[('Status','Out now'),('Engine','Unity, 3D'),('Play','itch.io'),('Google Play','Date to be announced')],
  links=[('Play on itch.io','https://sideflow.itch.io/gnome-rush')], note=None),
 dict(slug='the-big-blow', name='The Big Blow', cls='g4', accent='#FF2BD6', status='Early access', pill='early',
  hub='A cozy open-world cleanup game. A freak storm scattered a town, and you put it back together.',
  tag='A freak storm scattered a whole town. Grab a glow blower and put it back together.',
  desc='The Big Blow is a cozy open-world cleanup game from Sideflow Games, in early access. Blow the grime off a storm-wrecked town, clean and sell what you find, and hunt for glowing lanterns.',
  about=['A cozy open-world cleanup game. A freak storm scattered a whole town, and you and your glow blower are the cleanup crew. Go anywhere, clean what you like, in whatever order you like.',
         'The mood is chill, with a light neon glow that comes back as the town gets cleaner.'],
  doing=['Blow the grime off streets, houses and buildings to unlock districts and bring the neon back',
         'Pick up thousands of items into an upgradable inventory',
         'Run them through the processor, carry them to the sell table and ring them up at the register',
         'Upgrade your travel box, your tools and your tank',
         'Hunt for rare glowing lanterns that grant special upgrades',
         'Find out what really caused the storm'],
  extras=[],
  facts=[('Status','Early access'),('Engine','Unity, first-person'),('Play','Free browser demo, or the Windows full game, on itch.io'),('Price','Demo free, full game $7.99')],
  links=[('Try it on itch.io','https://sideflow.itch.io/the-big-blow')],
  note='The browser demo covers the start area and the first zone. The rest of the town is in the full game.'),
 dict(slug='neon-nectar', name='Neon Nectar', cls='g5', accent='#C6FF3D', status='Early access', pill='early',
  hub='An endless neon butterfly garden. Grow it, fill it, collect every species.',
  tag='An endless neon butterfly garden.',
  desc='Neon Nectar is a butterfly garden incremental game from Sideflow Games, in early access. Build a garden, attract butterflies and collect every species, real and invented. Play in your browser or download it for Windows.',
  about=['Build a garden, attract butterflies and collect every species. Neon Nectar is an incremental game that never really ends: prestige, start again and grow something bigger.',
         'Some of the species are real, and some are ours, invented for Neon Nectar. There is plenty to do while you wait, and a few minor threats to keep an eye on.',
         'Neon Nectar is in early access. You can play it right now in your browser or download the Windows version, and it will keep growing.'],
  doing=['Build beds and grow a terraced neon garden','Attract and collect butterflies, real and invented','Visit new zones, each with its own beds and flowers','Prestige to start again with a bigger garden'],
  extras=[('Zones',['Backyard','Meadow','Wetland','Rainforest','Moonlit Grove'])],
  facts=[('Status','Early access'),('Engine','Unity, 3D'),('Play','Browser or Windows download on itch.io')],
  links=[('Play on itch.io','https://sideflow.itch.io/neon-nectar')], note='Early access means the game is still being built, so expect updates and changes.'),
 dict(slug='sapiens-go-home', name='Sapiens Go Home', cls='g6', accent='#FF2BD6', status='Early access', pill='early',
  hub='A reverse alien invasion. The humans are the aliens, and the galaxy is not ready.',
  tag='The aliens are us.',
  desc='Sapiens Go Home is a reverse alien invasion game from Sideflow Games, in early access. Humans are the invaders. Merge units, then run the battle. Play in your browser or download it for Windows.',
  about=['A reverse alien invasion. You command the human fleet, and the humans are the invaders landing on somebody else\u2019s planet. It is wonky, wild and outlandish on purpose.',
         'Merge your units on the mothership, then watch the battle on the planet below, and step in when you want to.',
         'Sapiens Go Home is in early access. You can play it right now in your browser or download the Windows version.'],
  doing=['Merge units on a floating mothership board','Land on the planet and run the battle on a big 3D battlefield','Click to take control of some of your units mid-fight','Take on worlds whose species each have their own quirks and defenses','Field corporate colonizers, clueless tourists and pure absurd mashups'],
  extras=[],
  facts=[('Status','Early access'),('Engine','Unity, 2D merge and 3D battlefield'),('Play','Browser or Windows download on itch.io'),('Long-term plan','300 worlds in 12 galaxies')],
  links=[('Play on itch.io','https://sideflow.itch.io/sapiens-go-home')], note='Early access starts with the first two galaxies. More are added over time.'),
 # When the itch page goes live: set links to [('Play the free demo','https://sideflow.itch.io/spread-thin')], status to 'Free demo' (pill 'early'),
 # and change 'Coming soon' in the facts, the note and the demo section.
 dict(slug='spread-thin', name='Spread Thin', cls='g7', accent='#C6FF3D', status='Demo coming soon', pill='dev',
  hub='A very weird butter-churning sandbox. Gramma left you a creamery. And the debt.',
  tag='Gramma left you a creamery. And the debt.',
  desc='Spread Thin is a 3D open-world butter-churning sandbox from Sideflow Games. Discover secret butters, build ridiculous churning machines and save Gramma\u2019s creamery. Free Windows demo coming soon, with Early Access to follow.',
  art=('banner.webp', 1600, 500, 'A giant tub of Gramma\u2019s butter on Main Street, with jars flying, a cow, two hens and cheering churners'), share='share.jpg',
  about=['Spread Thin is a 3D open-world butter-churning sandbox set on Butter Island, where the cream is fresh, the customers are impatient, and nobody has ever asked if you should put the jar in a washing machine.',
         'Fill a jar with cream. Add something you found on the beach. Shake it, throw it, wash it or build a machine to launch it. Then open the lid and find out what you made.',
         'Every butter is a secret until you make it. What you get depends on what goes in the jar, how it\u2019s churned, and what\u2019s going on outside. Some butters only happen at dusk, in the fog, or in the middle of a storm.'],
  doing=['Gather ingredients around the island, from sea salt to bottled fog',
         'Churn by hand, in Gramma\u2019s rocking chair, or in the washer at Suds & Spuds, the laundromat that also sells baked potatoes',
         'Build a churning machine out of ramps, fans, springs, a bowling ball and a giant toaster, then watch it run',
         'Serve customers at the counter before they give up and leave',
         'Rent a bike, eat a potato and explore a whole seaside town'],
  sections=[('The free demo', ['The demo is Creamery Cove, the first part of the island. Find 12 butters and save up 300 Butter Bucks to fix the old bridge and you\u2019ve finished it, but the creamery stays open for as long as you like.'],
             ['25 butters to discover','A build yard with 24 machine parts to unlock','15 Acheesements. Yes, that\u2019s what they\u2019re called.','Three save slots, and a churner you can dress up yourself','Keyboard and mouse, or a controller']),
            ('Coming in Early Access', ['Early Access opens up the rest of what\u2019s been built so far: 618 butters, 19 ways to churn, a build yard in every area, and a story about a very smug margarine company that wants your island.'],
             ['Buttercup Meadows: a dancing cow, goats on a treadmill, and a catapult','Shipwreck Reef: Captain Bev, a manatee, and a submarine that churns','Margarine Swamp: airboats, bullfrogs, and sneaking around Margarine Corp','Cheese Caves: a minecart coaster and the biggest cow you\u2019ve ever seen']),
            ('The plan for the finished game', [], ['1,000 butters','More of the island to explore','The rest of the story','Online co-op for up to four churners, some time after Early Access starts'])],
  extras=[],
  facts=[('Status','In development'),('Demo','Coming soon, free'),('Early Access','Date to be announced'),('Engine','Unity, 3D'),('Platform','Windows'),('Play','itch.io'),('Players','Single-player'),('Price','To be announced')],
  links=[], note='The demo is on its way to itch.io. The link will go up here as soon as it\u2019s live.'),
]
BY = {g['slug']: g for g in GAMES}

# ------------------------------------------------------- shared pieces/templates
def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f: return f.read()
def write(p, s):
    full = os.path.join(ROOT, p); os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f: f.write(s)

base = read('indie-games/index.html')
# strip anything this generator added earlier so we always start from clean shared parts
CSS_MARK_A, CSS_MARK_B = '/* games-css:start */', '/* games-css:end */'
base = re.sub(r'\s*' + re.escape(CSS_MARK_A) + r'.*?' + re.escape(CSS_MARK_B), '', base, flags=re.S)
HEAD_LINKS = re.search(r'(<link rel="preconnect".*?rel="stylesheet">)', base, re.S).group(1)
FAV = re.search(r'<link rel="icon" href="[^"]+">', base).group(0)
STYLE = re.search(r'<style>(.*?)</style>', base, re.S).group(1)
STYLE = re.sub(r'\s*/\* nav-css:start \*/.*?/\* nav-css:end \*/', '', STYLE, flags=re.S)
NAV = re.search(r'<nav class="site-nav".*?</nav>', base, re.S).group(0)
NAV = re.sub(r'<li class="has-menu">.*?</ul></li>', '<li><a href="/indie-games/">Indie Games</a></li>', NAV, flags=re.S)
NAV = re.sub(r'<script>/\* nav-menu \*/.*?</script>', '', NAV, flags=re.S)
FOOTER = re.search(r'<footer>.*?</footer>', base, re.S).group(0)

GAMES_CSS = CSS_MARK_A + '''
.pill { display: inline-block; align-self: flex-start; font-size: 0.8rem; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: var(--void); background: var(--lime); border-radius: 999px; padding: 2px 12px; }
.pill.dev { background: var(--cyan); }
.pill.early { background: var(--magenta); color: var(--void); }
.gtitle { font-family: var(--display); font-size: clamp(2.6rem, 8vw, 5.2rem); line-height: 1; margin: 14px 0 0; color: var(--ghost); overflow-wrap: anywhere; }
.gtitle.g1 { text-shadow: 0 0 2px color-mix(in srgb, var(--magenta) 45%, transparent), 0 0 12px color-mix(in srgb, var(--magenta) 32%, transparent); }
.gtitle.g2 { text-shadow: 0 0 2px color-mix(in srgb, var(--lime) 45%, transparent), 0 0 12px color-mix(in srgb, var(--lime) 32%, transparent); }
.gtitle.g3 { text-shadow: 0 0 2px color-mix(in srgb, var(--cyan) 45%, transparent), 0 0 12px color-mix(in srgb, var(--cyan) 32%, transparent); }
.gtitle.g4 { text-shadow: 0 0 2px color-mix(in srgb, var(--magenta) 45%, transparent), 0 0 12px color-mix(in srgb, var(--cyan) 32%, transparent); }
.gtitle.g5 { text-shadow: 0 0 2px color-mix(in srgb, var(--lime) 45%, transparent), 0 0 12px color-mix(in srgb, var(--cyan) 32%, transparent); }
.gtitle.g6 { text-shadow: 0 0 2px color-mix(in srgb, var(--magenta) 45%, transparent), 0 0 12px color-mix(in srgb, var(--lime) 32%, transparent); }
.game h2.g5 { text-shadow: 0 0 2px color-mix(in srgb, var(--lime) 45%, transparent), 0 0 12px color-mix(in srgb, var(--cyan) 32%, transparent); }
.game h2.g6 { text-shadow: 0 0 2px color-mix(in srgb, var(--magenta) 45%, transparent), 0 0 12px color-mix(in srgb, var(--lime) 32%, transparent); }
.gtitle.g7 { text-shadow: 0 0 2px color-mix(in srgb, #FFCC45 45%, transparent), 0 0 12px color-mix(in srgb, #FFCC45 32%, transparent); }
.game h2.g7 { text-shadow: 0 0 2px color-mix(in srgb, #FFCC45 45%, transparent), 0 0 12px color-mix(in srgb, #FFCC45 32%, transparent); }
.gtitle.g8 { text-shadow: 0 0 2px color-mix(in srgb, var(--cyan) 45%, transparent), 0 0 12px color-mix(in srgb, var(--magenta) 32%, transparent); }
.game h2.g8 { text-shadow: 0 0 2px color-mix(in srgb, var(--cyan) 45%, transparent), 0 0 12px color-mix(in srgb, var(--magenta) 32%, transparent); }
.gside { display: grid; gap: 24px; justify-items: stretch; }
.gvid { display: block; width: 100%; max-width: 380px; height: auto; aspect-ratio: 9 / 16; margin: 0 auto; border-radius: 16px; border: 1px solid var(--edge); background: var(--void); }
.gart { display: block; width: 100%; height: auto; border-radius: 16px; border: 1px solid var(--edge); margin-top: 32px; }
.gsec { margin-top: 34px; }
.gsec + .note, .gbody p.note { margin-top: 24px; }
.game h2 a { color: inherit; text-decoration: none; }
.ghero { padding-block: 40px 48px; background: radial-gradient(ellipse at 15% 0%, color-mix(in srgb, var(--accent, #19F0FF) 11%, transparent), transparent 62%); border-bottom: 1px solid var(--edge); }
.back { display: inline-flex; align-items: center; min-height: 44px; font-weight: 700; text-decoration: none; }
.gtag { font-size: clamp(1.1rem, 2.4vw, 1.5rem); color: var(--muted); max-width: 44ch; margin: 16px 0 0; }
.gbody { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); gap: 32px; align-items: start; }
.gbody h2 { font-size: clamp(1.5rem, 3.2vw, 2.1rem); margin: 0 0 14px; }
.gbody h3 { font-family: var(--display); font-size: 0.8rem; letter-spacing: 0.3em; text-transform: uppercase; color: var(--cyan); margin: 26px 0 10px; }
.gbody p { color: var(--muted); margin: 0 0 14px; max-width: 62ch; }
.gbody ul.list { color: var(--muted); padding-left: 1.2em; display: grid; gap: 8px; margin: 0; }
.panel { border: 1px solid var(--edge); background: var(--panel); border-radius: 16px; padding: 24px; }
.facts dl { display: grid; grid-template-columns: auto minmax(0, 1fr); gap: 12px 18px; margin: 0; }
.facts dt { color: var(--cyan); font-family: var(--display); font-size: 0.72rem; letter-spacing: 0.2em; text-transform: uppercase; padding-top: 4px; }
.facts dd { margin: 0; }
.note { border-left: 3px solid var(--lime); padding: 8px 14px; color: var(--muted); background: rgba(198,255,61,0.06); border-radius: 0 8px 8px 0; margin-top: 18px; }
.morehead { margin-bottom: 20px; }
.more { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 14px; }
.gcard { display: flex; flex-direction: column; gap: 8px; align-items: flex-start; border: 1px solid var(--edge); background: var(--panel); border-radius: 14px; padding: 18px; text-decoration: none; color: var(--ghost); min-width: 0; }
.gcard:hover, .gcard:focus-visible { border-color: var(--cyan); }
.gcard strong { font-family: var(--display); font-size: 1.15rem; font-weight: 400; }
.gcard .blurb { color: var(--muted); font-size: 0.95rem; }
.gcard .go { margin-top: auto; color: var(--cyan); font-weight: 700; }
.site-nav ul a[aria-current="true"] { color: var(--ghost); border-bottom-color: var(--cyan); }
@media (max-width: 860px) { .gbody { grid-template-columns: minmax(0, 1fr); } }
''' + CSS_MARK_B

NAV_CSS_A, NAV_CSS_B = '/* nav-css:start */', '/* nav-css:end */'
NAV_CSS = NAV_CSS_A + '''
.site-nav ul > li { position: relative; }
.has-menu { display: flex; align-items: center; }
.has-menu > a { padding-right: 4px !important; }
.menu-toggle { all: unset; box-sizing: border-box; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; min-width: 32px; min-height: 44px; color: var(--muted); border-radius: 8px; }
.menu-toggle:hover, .menu-toggle:focus-visible { color: var(--ghost); background: rgba(25,240,255,0.08); }
.menu-toggle:focus-visible { outline: 2px solid var(--cyan); outline-offset: 1px; }
.menu-toggle svg { width: 12px; height: 12px; transition: transform .15s; }
.has-menu.open .menu-toggle svg { transform: rotate(180deg); }
.site-nav ul.submenu { display: none; position: absolute; top: 100%; right: 0; min-width: 230px; flex-direction: column; flex-wrap: nowrap; gap: 2px; padding: 8px; background: var(--panel); border: 1px solid var(--edge); border-radius: 12px; box-shadow: 0 12px 32px rgba(0,0,0,0.5), 0 0 12px rgba(25,240,255,0.04); z-index: 60; }
.has-menu.open > .submenu { display: flex; }
@media (hover: hover) { .has-menu:hover > .submenu { display: flex; } }
.site-nav ul.submenu a { width: 100%; border-bottom: 0; padding: 0 12px; white-space: nowrap; }
.site-nav ul.submenu a[aria-current="true"], .site-nav ul.submenu a[aria-current="page"] { color: var(--cyan); background: rgba(25,240,255,0.08); }
.submenu .tag { margin-left: auto; padding-left: 14px; font-family: var(--display); font-size: 0.62rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); }
.submenu li.sep { border-top: 1px solid var(--edge); margin-top: 4px; padding-top: 4px; }
''' + NAV_CSS_B

NAV_JS = '''<script>/* nav-menu */(function(){var m=document.querySelector('.has-menu');if(!m)return;var b=m.querySelector('.menu-toggle');function set(o){m.classList.toggle('open',o);b.setAttribute('aria-expanded',o?'true':'false');}b.addEventListener('click',function(e){e.stopPropagation();set(!m.classList.contains('open'));});document.addEventListener('click',function(e){if(!m.contains(e.target))set(false);});document.addEventListener('keydown',function(e){if(e.key==='Escape'&&m.classList.contains('open')){set(false);b.focus();}});})();</script>'''

CHEV = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4l4 4 4-4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def menu_html(cur_slug, hub_attr):
    items = ''.join('<li><a href="/games/%s/"%s>%s</a></li>' % (g['slug'], ' aria-current="page"' if g['slug'] == cur_slug else '', H(g['name'])) for g in GAMES)
    return ('<li class="has-menu"><a href="/indie-games/"%s>Indie Games</a>'
            '<button class="menu-toggle" type="button" aria-expanded="false" aria-controls="games-menu" aria-label="Show games menu">%s</button>'
            '<ul class="submenu" id="games-menu"><li><a href="/indie-games/">All games</a></li>%s</ul></li>') % (hub_attr, CHEV, items)

FOOT_OLD = '<p><a href="https://sideflow.itch.io/the-big-blow" target="_blank" rel="noopener">The Big Blow on itch.io</a></p>'
FOOT_NEW = FOOT_OLD + '\n      <p><a href="https://sideflow.itch.io/neon-nectar" target="_blank" rel="noopener">Neon Nectar on itch.io</a></p>\n      <p><a href="https://sideflow.itch.io/sapiens-go-home" target="_blank" rel="noopener">Sapiens Go Home on itch.io</a></p>'
FOOT_RR = '<p><a href="https://sideflow.itch.io/rescue-rig" target="_blank" rel="noopener">Rescue Rig on itch.io</a></p>'
FOOT_GOOBER = '<p><a href="https://sideflow.itch.io/hang-on-goober" target="_blank" rel="noopener">Hang On, Goober! on itch.io</a></p>'
def add_foot(t):
    if 'Neon Nectar on itch.io' not in t: t = t.replace(FOOT_OLD, FOOT_NEW, 1)
    return t if 'Hang On, Goober! on itch.io' in t else t.replace(FOOT_RR, FOOT_GOOBER + '\n      ' + FOOT_RR, 1)
FOOTER = add_foot(FOOTER)

def nav_for(current, cur_slug=None):
    n = NAV.replace(' aria-current="page"', '').replace(' aria-current="true"', '')
    if current[0] == 'home': n = n.replace('href="/">Home', 'href="/" aria-current="page">Home', 1)
    if current[0] == 'mc': n = n.replace('href="/minecraft-mods/">Minecraft Mods', 'href="/minecraft-mods/" aria-current="page">Minecraft Mods', 1)
    hub_attr = ' aria-current="%s"' % current[1] if current[0] == 'games' else ''
    n = n.replace('<li><a href="/indie-games/">Indie Games</a></li>', menu_html(cur_slug, hub_attr), 1)
    return n.replace('</nav>', '</nav>' + NAV_JS, 1)

def page(title, desc, path, body, nav_current, accent=None, cur_slug=None, share=None):
    canon = SITE + path
    share_tags = '\n<meta property="og:image" content="%s%s">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">' % (canon, share) if share else ''
    style_attr = ' style="--accent: %s"' % accent if accent else ''
    return f'''<!doctype html>
<html lang="en">
<head>
<script src="/consent.js" defer></script>

<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{H(title)}</title>
<meta name="description" content="{H(desc, quote=True)}">
<link rel="canonical" href="{canon}">
{FAV}
<meta property="og:title" content="{H(title, quote=True)}">
<meta property="og:description" content="{H(desc, quote=True)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">{share_tags}
<meta name="theme-color" content="#0B0B1A">
{HEAD_LINKS}
<style>{STYLE}
{GAMES_CSS}
{NAV_CSS}
</style>
</head>
<body{style_attr}>

<div id="scroller">
{nav_for(nav_current, cur_slug)}

{body}
{FOOTER}
</div>
</body>
</html>
'''

def pill(g): return '<span class="pill %s">%s</span>' % (g['pill'] if g['pill'] != 'live' else 'live', H(g['status']))

def chips(items, label): return '<ul class="chips" aria-label="%s">%s</ul>' % (H(label), ''.join('<li>%s</li>' % H(i) for i in items))

def game_card(g):
    btns = '<a class="btn solid" href="/games/%s/">Game page</a>' % g['slug']
    if g['links']:
        btns += ''.join('<a class="btn" href="%s" target="_blank" rel="noopener">%s</a>' % (u, H(t)) for t, u in g['links'])
    return f'''
      <article class="game">
        {pill(g)}
        <h2 class="{g['cls']}"><a href="/games/{g['slug']}/">{H(g['name'])}</a></h2>
        <p>{H(g['hub'])}</p>
        <ul class="chips" aria-label="{H(g['name'])} details">{''.join('<li>%s</li>' % H(v) for k, v in g['facts'] if k in ('Engine','Status'))}</ul>
        <div class="cta">{btns}</div>
      </article>
'''

def small_card(g):
    return f'''<a class="gcard" href="/games/{g['slug']}/">{pill(g)}<strong>{H(g['name'])}</strong><span class="blurb">{H(g['hub'])}</span><span class="go">See the game &rarr;</span></a>'''

# ----------------------------------------------------------------- game pages
def game_page(g):
    others = [o for o in GAMES if o['slug'] != g['slug']]
    about = ''.join('<p>%s</p>' % H(p) for p in g['about'])
    doing = '<ul class="list">%s</ul>' % ''.join('<li>%s</li>' % H(d) for d in g['doing'])
    extras = ''.join('<h3>%s</h3>%s' % (H(t), chips(items, t)) for t, items in g['extras'])
    facts = ''.join('<dt>%s</dt><dd>%s</dd>' % (H(k), H(v)) for k, v in g['facts'])
    sections = ''.join('<div class="gsec"><h2>%s</h2>%s<ul class="list">%s</ul></div>' % (H(t), ''.join('<p>%s</p>' % H(p) for p in ps), ''.join('<li>%s</li>' % H(i) for i in items)) for t, ps, items in g.get('sections', []))
    art = '\n    <img class="gart" src="/games/%s/%s" width="%d" height="%d" alt="%s">' % ((g['slug'],) + g['art'][:3] + (H(g['art'][3], quote=True),)) if g.get('art') else ''
    note = '<p class="note">%s</p>' % H(g['note']) if g['note'] else ''
    side = '<aside class="panel facts" aria-label="Game details">\n      <dl>%s</dl>\n    </aside>' % facts
    if g.get('video'):
        v, poster, vw, vh, label = g['video']; at = '/games/%s/' % g['slug']
        side = '<div class="gside">%s\n    <video class="gvid" controls playsinline preload="none" width="%d" height="%d" poster="%s" aria-label="%s"><source src="%s" type="video/mp4"></video></div>' % (side, vw, vh, at + poster, H(label, quote=True), at + v)
    cta = ''.join('<a class="btn%s" href="%s" target="_blank" rel="noopener">%s</a>' % (' solid' if i == 0 else '', u, H(t)) for i, (t, u) in enumerate(g['links']))
    if not g['links']:
        cta = '<a class="btn solid" href="/indie-games/">See all games</a>'
    else:
        cta += '<a class="btn" href="/indie-games/">All games</a>'
    body = f'''<main>
<section class="ghero">
  <div class="wrap">
    <a class="back" href="/indie-games/">&larr; All games</a>
    <p class="eyebrow" style="margin-top: 18px">Indie Games</p>
    {pill(g)}
    <h1 class="gtitle {g['cls']}">{H(g['name'])}</h1>
    <p class="gtag">{H(g['tag'])}</p>
    <div class="cta">{cta}</div>{art}
  </div>
</section>

<section>
  <div class="wrap gbody">
    <div>
      <h2>About</h2>
      {about}
      <h3>What you do</h3>
      {doing}
      {sections}{extras}
      {note}
    </div>
    {side}
  </div>
</section>

<section style="padding-top: 0">
  <div class="wrap">
    <h2 class="morehead" style="font-size: clamp(1.4rem, 3vw, 1.9rem)">More from Sideflow</h2>
    <div class="more">{''.join(small_card(o) for o in others)}</div>
  </div>
</section>
</main>
'''
    return page('%s | Sideflow Games' % g['name'], g['desc'], '/games/%s/' % g['slug'], body, ('games', 'true'), g['accent'], g['slug'], g.get('share'))

for g in GAMES:
    write('games/%s/index.html' % g['slug'], game_page(g))

# ----------------------------------------------------------------- hub page
hub_body = f'''<main>
<section class="head" style="padding-bottom: 80px">
  <div class="wrap">
    <p class="eyebrow">Indie Games</p>
    <h1 style="font-family: var(--display); font-size: clamp(2.4rem, 7vw, 4.6rem); line-height: 1; text-shadow: 0 0 2px color-mix(in srgb, var(--cyan) 45%, transparent), 0 0 12px color-mix(in srgb, var(--cyan) 32%, transparent)">Eight games, all a little sideways.</h1>
    <p class="lede">Hang On, Goober!, Rescue Rig, Box Alarm and Gnome Rush are out on itch.io, and The Big Blow, Neon Nectar and Sapiens Go Home are in early access. Spread Thin is next, with a free demo on the way. Pick a game to see the details.</p>
    <div class="games">
{''.join(game_card(g) for g in GAMES)}
    </div>
  </div>
</section>
</main>
'''
write('indie-games/index.html', page('Indie Games | Sideflow Games',
      'Indie games from Sideflow Games: Hang On, Goober!, Rescue Rig, Box Alarm, Gnome Rush, The Big Blow, Neon Nectar, Sapiens Go Home and Spread Thin.',
      '/indie-games/', hub_body, ('games', 'page')))

# ----------------------------------------------------------------- home page
home = read('index.html')
home = re.sub(r'\s*' + re.escape(CSS_MARK_A) + r'.*?' + re.escape(CSS_MARK_B), '', home, flags=re.S)
home = home.replace('</style>\n</head>', GAMES_CSS + '\n</style>\n</head>', 1)
# the Indie Games card: hub link instead of individual play buttons
card_pat = re.compile(r'<h3>\w+ indie games</h3>\s*<p>.*?</p>\s*<div class="cta".*?</div>', re.S)
new_card = ('<h3>Eight indie games</h3>\n          <p>Hang On, Goober!, Rescue Rig, Box Alarm and Gnome Rush are out on itch.io, and The Big Blow, Neon Nectar and Sapiens Go Home are in early access. Spread Thin is next, with a free demo on the way.</p>\n          '
            '<div class="cta" style="margin-top: 0"><a class="btn solid" href="/indie-games/">Browse all games</a></div>')
if card_pat.search(home):
    home = card_pat.sub(lambda m: new_card, home, count=1)
else:
    raise SystemExit('Home games card not found')
home = home.replace('aria-label="Rescue Rig, Box Alarm, Gnome Rush and The Big Blow, all on itch.io"', 'aria-label="Rescue Rig, Box Alarm, Gnome Rush and The Big Blow"')
home = home.replace('Rescue Rig, Gnome Rush and The Big Blow are out on itch.io, and Box Alarm is playable while it is still in development. ', 'Rescue Rig, Box Alarm, Gnome Rush and The Big Blow are out on itch.io. ')
home = home.replace('Rescue Rig, Box Alarm, Gnome Rush and The Big Blow are out on itch.io. Neon Nectar and Sapiens Go Home are on the way.', 'Rescue Rig, Box Alarm and Gnome Rush are out on itch.io, and The Big Blow, Neon Nectar and Sapiens Go Home are in early access.')
home = home.replace('<span class="s">NOW ON ITCH.IO</span>', '<span class="s">ON ITCH.IO</span>')
GRID_A, GRID_B = '<!-- games-grid:start -->', '<!-- games-grid:end -->'
home = re.sub(re.escape(GRID_A) + r'.*?' + re.escape(GRID_B) + r'\n?', '', home, flags=re.S)
grid = f'''{GRID_A}
  <section style="padding-top: 0">
    <div class="wrap">
      <p class="eyebrow">The games</p>
      <h2 class="morehead" style="font-size: clamp(1.7rem, 4vw, 2.6rem)">Pick one. Play it sideways.</h2>
      <div class="more">{''.join(small_card(g) for g in GAMES)}</div>
    </div>
  </section>
{GRID_B}
'''
home, n = re.subn(r'(\n\s*</section>\n)(</main>)', lambda m: m.group(1) + grid + m.group(2), home, count=1)
assert n == 1, 'could not place the games grid on Home'
home = re.sub(r'\s*' + re.escape(NAV_CSS_A) + r'.*?' + re.escape(NAV_CSS_B), '', home, flags=re.S)
home = home.replace('</style>\n</head>', NAV_CSS + '\n</style>\n</head>', 1)
home = re.sub(r'<nav class="site-nav".*?</nav>(<script>/\* nav-menu \*/.*?</script>)?', lambda m: nav_for(('home', 'page')), home, count=1, flags=re.S)
home = add_foot(home)
write('index.html', home)

mc = read('minecraft-mods/index.html')
mc = re.sub(r'\s*' + re.escape(NAV_CSS_A) + r'.*?' + re.escape(NAV_CSS_B), '', mc, flags=re.S)
mc = mc.replace('</style>\n</head>', NAV_CSS + '\n</style>\n</head>', 1)
mc = re.sub(r'<nav class="site-nav".*?</nav>(<script>/\* nav-menu \*/.*?</script>)?', lambda m: nav_for(('mc', 'page')), mc, count=1, flags=re.S)
mc = add_foot(mc)
write('minecraft-mods/index.html', mc)

# ----------------------------------------------------------------- casting page (hand-written; only its menu is kept in step)
cast = read('casting/index.html')
cast = re.sub(r'(<ul class="submenu" id="games-menu"><li><a href="/indie-games/">All games</a></li>).*?(</ul>)', lambda m: m.group(1) + ''.join('<li><a href="/games/%s/">%s</a></li>' % (g['slug'], H(g['name'])) for g in GAMES) + m.group(2), cast, count=1, flags=re.S)
write('casting/index.html', add_foot(cast))

# ----------------------------------------------------------------- sitemap
urls = ['', 'minecraft-mods/', 'indie-games/'] + ['games/%s/' % g['slug'] for g in GAMES] + ['home/privacy', 'casting/']
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      ''.join('  <url><loc>%s/%s</loc></url>\n' % (SITE, u) for u in urls) + '</urlset>\n')
print('generated', len(GAMES), 'game pages, hub, home grid, sitemap')
