<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/overview-dark.png">
    <img src="docs/screens/app-light.png" alt="The entgeist app" width="840">
  </picture>
</p>

# entgeist

A Mac app and command that turn off Apple Intelligence and delete its models. The name is German: *ent-* removes, and *Geist* is the ghost in the machine.

entgeist is based on [RemoveMacAI](https://github.com/omlahore/RemoveMacAI) by Om Lahore, which builds on [pared](https://github.com/4evy/pared) by 4evy. It is a separate project. Om Lahore and 4evy have no part in it and give no support for it. entgeist has no license keys and nothing to buy.

English | [简体中文](README.zh-CN.md)

The app starts with Apple Intelligence alone. More tools stop analytics and ads, quiet pop-ups, switch off the background updaters of other apps, and get disk space back. You see every change before it happens, and settings can be restored. Storage cleanup deletes snapshots and unavailable simulators right away.

<p align="center">
  <a href="https://github.com/bj-data-eng/entgeist/releases/latest/download/entgeist.zip"><img src="docs/download.svg" alt="Download for Mac" width="236" height="56"></a>
</p>

## Maintenance

macOS can undo some of your choices. An update can reset a setting, and a restart can turn the personal knowledge graph on again. entgeist can correct both from the background:

- **Settings:** at the first login after a macOS update, entgeist restores the settings that the update reset. It tells you when the profile needs your approval again.
- **Weekly clean-up:** every Sunday, entgeist moves files that rebuild themselves to the Trash. These files are Xcode build data and device support, iPhone and iPad updates, and old macOS installers. The clean-up uses files that you own, so it needs no password. Empty the Trash to free the space.
- **Knowledge graph:** while the graph is stopped, entgeist checks it at each login and stops it again if necessary.

The first two are off until you turn them on. Use the Maintenance page in the app, or the command line:

```sh
entgeist maintenance watch on
entgeist maintenance clean on
```

`entgeist maintenance` shows which of the two are on. These tasks run on your Mac and make no network requests. They need an installed copy, such as the app in Applications.

## Install

### The app

Open Terminal (Applications > Utilities), paste this line and press Return:

```sh
curl -fsSL https://raw.githubusercontent.com/bj-data-eng/entgeist/main/install.sh | bash -s app
```

It downloads the latest release, checks its SHA-256 checksum and code signature, puts entgeist in Applications and opens it. Set `ENTGEIST_DEST` to install in another folder. Set `ENTGEIST_URL` to use another release folder, including a `file://` URL.

To download it yourself instead, get `entgeist.zip` from the [latest release](https://github.com/bj-data-eng/entgeist/releases/latest), unzip it and drag entgeist to Applications. Releases have an ad hoc signature and no Apple notarization, so macOS blocks a copy that a browser downloaded. To open it, go to System Settings > Privacy & Security and click Open Anyway.

After an update, macOS can ask for Full Disk Access again, because each release has a new signature.

### The command line

```sh
curl -fsSL https://raw.githubusercontent.com/bj-data-eng/entgeist/main/install.sh | bash
```

This runs the command-line version from a temporary folder and installs nothing.

The app and the command line are the same program and share the same undo history. Choose entgeist > Install Command Line Tool… in the app to get the `entgeist` command.

## What it does

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/privacy-dark.png">
    <img src="docs/screens/settings-light.png" alt="Privacy settings in entgeist" width="840">
  </picture>
</p>

The app opens on Apple Intelligence alone. **Show More Tools** in the sidebar brings in the rest. A switch is on while its feature is on. Changes wait for your review, except on the Background Items and Maintenance pages, where a switch acts at once.

| Section | What you can turn off or change |
|---|---|
| Apple Intelligence | Siri, Writing Tools, Genmoji, Image Playground, ChatGPT, summaries in Mail, Messages, Safari, Notes and notifications, inline predictions, Spatial Photos, Photos Clean Up, Xcode predictive completion. The models are deleted and blocked from downloading again. Keep any feature you use. |
| Privacy | Mac Analytics, personalized ads, Improve Siri and Dictation, Improve Search, Spotlight internet results, Look Up suggestions, Safari search suggestions, Game Center. The personal knowledge graph: see what it holds, or stop it. |
| Annoyances | Clicking the wallpaper hiding every window, desktop widgets, the media keys, all Music launches (including AirPods; opt-in), iPhone Mirroring |
| Apple apps | Apple Music in the Music app, the Book Store, unused Apple apps in the Dock |
| Finder | File extensions, hidden files, the path and status bars, folders first, searching the current folder, the extension warning, `.DS_Store` files on network drives, emptying the Trash after 30 days, saving to your Mac instead of iCloud, the Library folder |
| Dock and windows | Recent apps, the auto-hide delay, bouncing icons, minimizing into the app icon, window animations, gaps between tiled windows, screenshot shadows |
| Typing | Autocorrect, smart quotes and dashes, the double-space period, automatic capitals, the accent menu on held keys |
| Background items | Updaters and helpers other apps install, such as Google's updater, shown with what they run and switched off one by one |
| Storage | Old macOS installers, aerial wallpaper videos, iPhone and iPad update files, Xcode build data and device support, unavailable simulators, app caches, Time Machine local snapshots, and Apple's optional apps (GarageBand and its sound library, iMovie, Keynote, Numbers, Pages) |

Two presets get you started. **Recommended** turns Apple Intelligence, analytics and ads off and removes the pop-ups, and leaves alone anything you rely on. **Maximum privacy** adds Game Center and Safari's search suggestions. Both add to what is already applied, and nothing changes until you review it.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/screens/review-dark.png">
    <img src="docs/screens/changes-light.png" alt="Reviewing changes before they are applied" width="600">
  </picture>
</p>

## Command line

| Command | Description |
|---|---|
| `entgeist` | Show the state of Apple Intelligence, then turn it off |
| `entgeist status` | Show each Apple Intelligence feature and the size of its models |
| `entgeist off --keep <features>` | Turn Apple Intelligence off but leave the listed features on |
| `entgeist on` | Turn Apple Intelligence back on and keep the other changes |
| `entgeist tweaks` | List every tweak and whether it is applied (`--json` for scripts) |
| `entgeist apply <tweaks>` | Apply tweaks by name |
| `entgeist apply --preset recommended` | Apply a preset, Apple Intelligence off included |
| `entgeist undo <tweaks>` | Undo tweaks by name |
| `entgeist background` | List other apps' background items; `off` or `on` with their labels |
| `entgeist clean` | Show the space you can get back; name items to move them to the Trash |
| `entgeist maintenance` | Show the tasks that run by themselves; `watch` or `clean` with `on` or `off` changes them |
| `entgeist export <file>` | Write the configuration profile for an MDM |
| `entgeist export <file> --for iphone\|ipad` | Write an iPhone or iPad profile |
| `entgeist revert` | Undo everything entgeist changed |
| `entgeist app` | Open the app |

`apply`, `undo`, `background` and `clean` show the change first and ask. `--yes` skips the question. For all of these except `background`, `--dry-run` shows the change and stops.

Tab completion for zsh, bash and fish is in [completions](completions). Each script says where it goes.

## For Mac admins

`entgeist export` writes the same configuration profile the app installs, so you can deploy it with Jamf, Kandji, Intune or any other MDM:

```sh
entgeist export entgeist.mobileconfig --preset recommended
entgeist export AI-off.mobileconfig --keep writing-tools
entgeist export Privacy.mobileconfig --no-ai analytics personalized-ads spotlight-web
```

It holds the Apple Intelligence restrictions, the download block for removed models and the locked tweaks. Per-user tweaks such as Finder and Dock settings aren't in the profile; `entgeist apply` sets those on each Mac. `entgeist tweaks --json` reports the state of every tweak for compliance scripts.

## iPhone and iPad

`export --for iphone` or `export --for ipad` writes a profile for that device:

```sh
entgeist export Phone.mobileconfig --for iphone
entgeist export Pad.mobileconfig --for ipad
```

An unsupervised phone only honors the Siri and ChatGPT switches.

## How it works

- **Locked settings** (Apple Intelligence and the tweaks marked with a lock) go in one configuration profile that you approve in System Settings, because macOS requires that. Removing the profile undoes all of them.
- **Other settings** are written the way `defaults write` writes them. entgeist first records each setting's previous value in `~/Library/Application Support/entgeist/journal.json`, and undo puts back exactly that value.
- **Models** are removed through Apple's asset service, and the profile points their downloads at a folder that doesn't exist on Apple's own download server, so macOS can't fetch them again.
- **Storage** cleanup moves files to the Trash, so they aren't gone until you empty it. Unavailable simulators and Time Machine local snapshots are deleted right away by `simctl` and `tmutil`.

System Integrity Protection stays on, and nothing under `/System` is modified. entgeist has no analytics. It asks GitHub for the latest version number when you choose Check for Updates… or when the optional weekly check runs.

## What it doesn't do

- **Delete Apple's built-in apps.** They live on the sealed system volume. Removing them needs System Integrity Protection off, and a failed attempt can leave the Mac unable to start. entgeist quiets them instead and removes the optional apps that Apple lets you delete.
- **Mass-disable Apple's background services.** With System Integrity Protection on, macOS refuses to unload most of them, and many start again whenever an app asks for them. entgeist switches off the one that unloads cleanly (the media keys) and other apps' background items.

## FAQ

**Does dictation still work?**
Yes. Dictation is a separate setting, and its speech models are not removed.

**Where do I use Photos Clean Up after keeping it enabled?**
Open a photo in Photos, choose **Edit**, then **Tools > Clean Up**. Photos Clean Up is not a separate switch in System Settings.

**Do macOS updates undo the changes?**
The profile persists across updates. If an update resets one of the other settings, entgeist shows it as not applied and you can apply it again. [Maintenance](#maintenance) can do that for you.

**Storage settings still lists Apple Intelligence after the models were deleted.**
Apple's asset service releases the models right away, but macOS deletes the files on its own schedule. Until then, System Settings > General > Storage keeps counting them under Apple Intelligence.

**Spotlight lost its new look, clipboard history or conversions.**
Reports so far point at two settings. In macOS 27 the Spotlight window runs as a process named Siri, so turning Siri off can change it: run `entgeist off --keep siri` and restart to check. Keeping Siri also keeps the foundation models, about 13 GB. If only web results and conversions are missing, try `entgeist undo spotlight-web`, which Recommended includes.

**Why is a process named Siri still running?**
In macOS 27 the Spotlight window runs as a process named Siri. Some system services also stay loaded; they are protected by System Integrity Protection.

**What stops working when Apple Intelligence is off?**
The features listed above, apps that use Apple's on-device models (the Foundation Models framework and the Use Model action in Shortcuts), Visual Intelligence and natural-language editing in Calendar.

## Requirements

macOS 15.1 or later on Apple silicon. Development and tests use macOS 27. Spatial Photos is not on macOS 15, so entgeist leaves it out there.

## Uninstall

Run `entgeist revert` or click Undo Everything in the app, then delete the app.

## Change from RemoveMacAI

entgeist has its own profile, settings and undo history, so it cannot undo what RemoveMacAI changed. Undo those changes with RemoveMacAI first. While the RemoveMacAI profile is installed, entgeist shows the Apple Intelligence features as locked off and the other settings of that profile as managed. `entgeist revert` leaves that profile in place. Remove it in System Settings > General > Device Management.

## License

[MIT](LICENSE). The copyright notice of RemoveMacAI is in `LICENSE`, and the notice of pared is in [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
