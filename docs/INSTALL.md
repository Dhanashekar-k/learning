# Installing on Mac, iPhone and iPad

The app is a Progressive Web App served from `https://<project-id>.web.app` (DEPLOY.md). Installing
it gives it its own icon and window, keeps it working offline, and keeps your sign-in. Nothing needs
the laptop, Claude, or a dev server once it is deployed.

## iPhone and iPad (Safari)

1. Open the address in **Safari**.
2. Tap **Share** (the square with an arrow), then **Add to Home Screen**, then **Add**. On iPad the
   Share button is at the top right of the address bar.
3. Open the app from the new icon (not from Safari) and sign in under **Settings** with email and
   password. The curriculum and the library download in the background; leave the app open for a
   minute the first time.

Notes for iOS and iPadOS:

- The home-screen app has its own storage, separate from Safari tabs: sign in inside the installed app.
- The app asks the browser to keep its storage persistent. Settings shows how much it uses
  (about 11 MB in Chrome with the full library; Safari reports its own figure).
- Safari can clear the data of a web app that has not been opened for several weeks. Your progress is
  in Firestore, so signing in again restores everything; the local copy matters only for offline use.
- Use email and password. Google sign-in uses a pop-up that some home-screen apps block.

## Mac

**Safari (macOS Sonoma or later):** open the address, then **File > Add to Dock**.

**Chrome or Edge:** open the address, then click the install icon at the right of the address bar
(or **⋮ > Cast, save and share > Install page as app**).

The installed app opens in its own window, appears in Launchpad and Spotlight, and works offline.

## Layouts

- **Phone, and iPad in portrait** (screens narrower than 900 px): one column; the sidebar becomes a
  menu behind the ☰ button. On a phone, long-press a board card for about a quarter of a second, then
  drag it.
- **iPad in landscape, and Mac:** the sidebar stays visible and can be collapsed to icons; task
  details open in a side drawer. On touch tablets, study pages use slightly larger text.
- **Board:** five columns, each at least 200 px wide; all five fit on a Mac window about 1,300 px wide
  or more, and on narrower screens the board scrolls sideways.

## Updates

When a new version is deployed, the app shows **Update available**; tap **Reload** when convenient.
Until then the installed version keeps working, including offline. Updates never touch your
progress, notes or answers.

## Offline

Everything you have opened or downloaded works offline: tracks, study pages, the library, the board,
notes and answers. Changes made offline are kept on the device and upload when the connection
returns; the pill at the top right shows how many are waiting.
