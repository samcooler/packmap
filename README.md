# Packmap

A dead-simple shared map for finding your friends. Open the pack link on your phone,
allow location, and everyone in the pack sees everyone else. When you close the app,
your last spot and trace stay visible for as long as you chose in Settings.

No build step: it is plain HTML, CSS and JavaScript.

## Try it on this computer

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

Then open http://127.0.0.1:8765. Until Firebase is set up it runs in **demo mode**:
nothing leaves the device and three pretend friends appear around you.

## Put it online (about 15 minutes, free)

Phones only give location to `https://` pages, so it has to be hosted to work for real.

1. Go to https://console.firebase.google.com and create a project (Analytics not needed).
2. **Build → Realtime Database → Create database.** Pick a region near the event; start in locked mode.
3. **Project settings → Your apps → Web (`</>`)**. Register an app and copy the `firebaseConfig`
   values into `config.js` (replace the `null`). Make sure `databaseURL` is included.
4. Deploy the site and the database rules (run in this folder, one at a time):

   ```bash
   npx firebase-tools login
   ```

   ```bash
   npx firebase-tools use --add
   ```

   ```bash
   npx firebase-tools deploy
   ```

5. Open the `https://<project>.web.app` address it prints, start a pack, tap **Invite**.

To use your own domain, add it under **Hosting → Add custom domain** and create the DNS
records it shows at your domain provider.

## Check before the event

Do these on real phones, ideally one iPhone and one Android, outdoors:

1. Open the pack link on both. Each should see the other's icon move within a few seconds.
2. Lock one phone. On the other, its icon should turn dashed with "left ... ago" within a minute.
3. Tap a friend, then **Directions**. Google Maps should open with a walking route.
4. Add to home screen from the pack link, open the icon, and confirm it lands in the same pack.
5. Screen-off sharing (below): set it up on one phone, lock it, walk a block, and confirm the icon
   keeps moving on the other phone with "screen off".

## Sharing with the screen off (optional, per person)

A web page cannot read location with the screen off. For that, a friend can install the free
[OwnTracks](https://owntracks.org) app and connect it from **Settings → Keep sharing with screen off**.
The button configures OwnTracks to post its location straight into that person's slot in the pack
(`groups/<pack>/ot/<member>` via Firebase's REST API), so no extra server is needed.

- OwnTracks must be allowed location **Always** and be in **Move** mode.
- In OwnTracks settings, **Remote control → Allow external configuration** must be on before the
  connect button works; it is off by default.
- It keeps sharing until it is set to **Quiet** or removed, even when Packmap is closed.
- Not yet tried on real phones. If the one-tap link does not import, the same settings can be typed
  into OwnTracks by hand: mode **HTTP**, and the URL
  `https://<databaseURL>/groups/<pack code>/ot/<member id>.json?print=silent`.

## Tech stack

1. **Frontend:** plain HTML, CSS and JavaScript, with no build step and no framework (`index.html`, `style.css`, `app.js`).
2. **PWA:** a service worker (`sw.js`) with network-first app files and cache-first libraries, map tiles and art; installs to the home screen and works on bad signal.
3. **Map:** Leaflet 1.9.4 for pins, traces and the festival mask, over a MapLibre GL vector basemap (OpenFreeMap tiles, custom night style in `map-style.json`), with OpenStreetMap raster tiles as a fallback.
4. **Backend:** Firebase Realtime Database (SDK 10.14.1 from gstatic) holds members, traces, marks, pings and pack settings, with live updates per member.
5. **Auth:** Firebase anonymous sign-in on each device, used only for pack ownership.
6. **Security:** `database.rules.json` validates every field; pack settings are owner-only, and a secret owner link restores ownership.
7. **Hosting:** Firebase Hosting (packmap-b07c5.web.app and the custom domain), deployed with `npx firebase-tools deploy`.
8. **Location:** the browser's Geolocation API while the app is open, plus OwnTracks for screen-off tracking; traces are tidied before they are drawn.
9. **Art:** animated WebP animal characters rendered from SVGs by `tools/render_animal.py` (headless Chrome, ImageMagick, img2webp), in a small set for pins and a large set for the card and picker.
10. **Demo and sound:** demo mode (`firebaseConfig = null`) runs on localStorage and BroadcastChannel with pretend friends; Web Audio plays the chime and howl pings.

## How it works

- `app.js`: everything. Map, location, live sync, UI.
- `map-style.json`: the night map style, drawn from free OpenFreeMap vector tiles (OpenStreetMap data) with
  MapLibre inside Leaflet. Streets, paths, parks, water and names only. Falls back to standard
  OpenStreetMap tiles if the vector map cannot start.
- `config.js`: Firebase settings. `null` means demo mode.
- `database.rules.json`: anyone who knows a pack's code can read and write that pack; nobody can list packs.
- `sw.js` + `manifest.webmanifest`: home-screen install and fast reopening on bad signal.
- `tools/make_icons.py`: regenerates the icons.
- `sounds/howl.m4a`: the wolf-howl ping sound ("Wolf Howl" by freeeverythingxx, from Pixabay).

The pack code in the link (`#g=...`) is the only key. Anyone with the link can see the pack.
Codes are random by default. When starting a pack you can choose your own (6 to 40 letters, numbers
or dashes), which gives a link like `packmap.samcooler.com/#howl-2026` but can be guessed.

## How people look on the map

- **On the move:** the ring breathes and an arrow shows which way they are heading (moved more than 25 m
  in the last minute or so).
- **Staying put:** a steady glowing ring.
- **Offline:** a smaller dashed ring with a grey icon and how long ago they were last seen.

## Marks and outlines

- **Marks:** tap the ★ button to mark the spot where you are standing for the pack, in one of six shapes and
  seven colours, with an optional note of up to 50 characters. Tapping a mark shows the note, who left it, and
  directions. One mark per person every 2 minutes (enforced in the app, not the database); marks disappear after
  3 hours, and whoever left one or a pack owner can remove it sooner. For 20 seconds after leaving one there is
  an Undo button, which also gives the mark back.
- **Outlines:** a pack owner can switch on a boundary drawn on everyone's map; everything outside it is dimmed. Outlines are defined in
  `OVERLAYS` at the top of `app.js` as lists of `[lat, lng]` corners.

## Pack owners

Whoever starts a pack owns it, and only owners can change pack-wide settings (the ping sound, the outline, and how
long offline people stay visible).
Each device signs in anonymously with Firebase in the background, and the database rules check that
identity. Ownership therefore belongs to a browser on a device, not to a person:

- An owner can tap anyone on the map and choose **More**, then **Make pack owner**, to add another owner. Do this
  for your own second device or home-screen icon, which count as separate devices.
- Clearing the browser's site data loses that device's ownership. As a backstop, an owner can make a secret
  **Owner recovery link** in Settings and save it somewhere private: opening it on any device makes that device
  an owner. Making a new link cancels the old one. The secret is kept where nobody can read it, and the database
  rules check it.
- The Firebase console ignores the rules, so the project's admin can always add an owner under
  `groups/<pack code>/meta/owners`.
- A pack with no owner (ones made before this feature) goes to the first person who changes its settings.

## Limits

- Location only updates while Packmap is open on screen. Browsers do not allow web pages
  to track with the screen off; see "Sharing with the screen off" for the workaround.
- On iPhone, a home-screen icon keeps its own storage: add it from the pack link in Safari,
  and you will be asked for your name once more the first time you open the icon.
