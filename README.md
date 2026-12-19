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
4. Install the tool and deploy the site and the database rules:

   ```bash
   npm install -g firebase-tools
   firebase login
   firebase use --add
   firebase deploy
   ```

5. Open the `https://<project>.web.app` address it prints, start a pack, tap **Invite**.

To use your own domain, add it under **Hosting → Add custom domain** and create the DNS
records it shows at your domain provider.

## How it works

- `app.js`: everything. Map (Leaflet + OpenStreetMap tiles, darkened in CSS), location, live sync, UI.
- `config.js`: Firebase settings. `null` means demo mode.
- `database.rules.json`: anyone who knows a pack's code can read and write that pack; nobody can list packs.
- `sw.js` + `manifest.webmanifest`: home-screen install and fast reopening on bad signal.
- `tools/make_icons.py`: regenerates the icons.

The pack code in the link (`#g=...`) is the only key. Anyone with the link can see the pack.

## Limits

- Location only updates while Packmap is open on screen. Browsers do not allow web pages
  to track with the screen off.
- On iPhone, a home-screen icon keeps its own storage: add it from the pack link in Safari,
  and you will be asked for your name once more the first time you open the icon.
