# Journal des changements

Ce fichier reprend l’historique cumulé de Droi. L’état actuel du projet est décrit dans le [README](README.md). Sauf mention contraire, ces évolutions ont été intégrées dans les builds publiés fin novembre 2026.

## Bureau et interface

- Bureau par défaut : pack KDE Plasma 6 natif de DroidDeck, profil Droi Aurora (fond vectoriel original, panneau flottant, Breeze Dark, accent bleu, plasmoid `org.droi.start` avec recherche KDE). L’ancienne disposition Plasma est sauvegardée une fois. Kickoff reste installable comme widget. Le rendu exact sous Android reste à valider sur l’appareil.
- Le shell GTK3 / Openbox inspiré de Windows 11, précédemment proposé comme interface unique, n’est plus le chemin principal. Il sert de secours si Plasma échoue. Metacity a été préféré à Openbox pour limiter un problème de menus contextuels Steam (voir ValveSoftware/steam-for-linux#9655 et #9273) ; Openbox reste un repli si Metacity ne démarre pas.
- Une phase antérieure proposait un sélecteur de huit environnements (Plasma, XFCE, LXQt, MATE, Cinnamon, LXDE, Enlightenment, IceWM), avec facteurs d’échelle X11, ajustements par bureau et corrections XFCE / Xwayland (`-displayfd`, verrou flock, pas d’écoute TCP). Ces interfaces alternatives ne sont plus exposées par le chemin principal.
- Échelle d’interface 100, 125, 150 (défaut) et 200 % pour les sessions X11 ; Plasma peut appliquer une échelle Wayland via kscreen-doctor lorsqu’un seul écran est détecté.

## Applications et configuration initiale

- La configuration initiale et Droi Update réparent automatiquement un dpkg interrompu (`dpkg --configure -a`, `apt-get -f install`) dans le contexte privilégié PRoot de DroidDeck (`droiddeck-root`, option `-0`), retirent les verrous orphelins s’il n’y a plus de processus apt/dpkg, et réessayent une fois l’étape en échec. Un wrapper `/usr/local/bin/dpkg` permet aussi de lancer `dpkg` depuis le terminal du bureau (l’invite `root@DroidDeck` n’est pas un vrai root).
- La session bureau et le terminal PRoot activent `--link2symlink`, pour que les applications (par exemple le cache WebKit de NAI Bridge) puissent créer des liens que SELinux refuse en liens physiques. Le chemin rapide PRoot est conservé : `link`/`linkat` n’y passent déjà pas. Le terminal n’est toujours pas lancé avec le faux root (`-0`) : apt et dpkg passent par `droiddeck-root` et le wrapper dpkg.
- Installation automatique de Brave (dépôt APT officiel signé), ChatGPT Desktop ARM64 et OpenCode au premier lancement, avec reprise par étapes et journal exportable.
- ChatGPT : paquet officiel HTTPS, mode latest ou version + empreinte épinglée, confirmation avant désactivation du sandbox sous PRoot, raccourci web retiré.
- OpenCode : d’abord paquet npm natif `@opencode/cli-linux-arm64`, puis installateur officiel v2 `https://opencode.ai/v2/install` sans NPM, dans un HOME temporaire, binaire testé avant remplacement. Depuis décembre 2026, l’installateur est vérifié par SHA-256 avant exécution.
- Consentement Chromium mémorisable par application (`droi-apps reset-sandbox`).
- Droi Update : mises à jour APT / Ubuntu sans `dist-upgrade` ni suppressions automatiques, plus contrôle de la release APK.
- Avant ouverture du bureau : vérification optionnelle d’un APK plus récent, puis configuration ou Droi Update.
- Notifications D-Bus propres à Droi ; Brave et ChatGPT passent par `droi-chromium-launch` (rendu logiciel X11, WebGL désactivé, journaux dans `~/.local/state/droi/`).
- Pack PRoot corrigé embarqué (`chatgpt-proot.patch`, sonde `statx` / `AT_EMPTY_PATH`). Le fast path PRoot suit le mode réel de la session.
- PipeWire démarré sur le bus D-Bus graphique et arrêté avec celui-ci.
- Autorisation de stockage partagé Android demandée au premier lancement et avant une nouvelle session.

## Windows, Steam et jeux

- Association EXE/MSI à Wine / Proton, profils graphiques (Performance, Compatibilité, Automatique), mode diagnostic, préparation de préfixe (`--prepare`), verrou anti-double lancement, annulation d’un lancement, gestionnaire de processus Wine (TERM puis KILL, même UID).
- Profils spécifiques : Geometry Dash en compatibilité logicielle, NFS Carbon en OpenGL logiciel par défaut. Test optionnel `--sync esync`.
- Téléchargeur du client Steam ARM64 : travailleurs parallèles bornés, répartition CDN, reprise et SHA-256 des composants. Fenêtres secondaires Steam ramenées dans la zone visible. Isolation du profil CEF bureau par rapport au profil Deck.
- Droi Game Downloader : frontend GTK de DepotDownloader 3.4.0 ARM64, sans stockage du mot de passe. Depuis décembre 2026, l’archive officielle est aussi contrôlée par SHA-256, en plus de la taille.

## Compilation et publication

- Workflow principal : clone de DroidDeck `d38fd373f0caf6574458abc574640f2d961d09d9`, patchs Android/Linux, sources Droi, `assembleRelease`, publication avec code de version `1000 + GITHUB_RUN_NUMBER`.
- Caches de runtime préparé, d’état incrémental Android (Gradle 8.10.2) et artefact `Droi-Linux-Hotfix` pour tester des scripts invités sans recompiler l’APK.
- Les anciens `desktop.patch`, `update.patch` et `build-rootfs.yml` (chemin Debian/Fedora / noVNC) ont été retirés : ils n’étaient plus utilisés par le workflow APK.
- Les scripts morts du sélecteur multi-bureaux (`droi-desktop-layout`, `droi-desktop-ui`, `droi-xfce`), jamais copiés dans l’APK, ont été retirés.
- Les releases publient l’APK ainsi que l’archive source correspondante et `SOURCES.txt`.
- Les changements limités à la documentation ou à la licence ne déclenchent plus le workflow de build. Les pull requests n’exécutent que les contrôles, pas la compilation ni la publication.

## Licence

Le dépôt inclut désormais le texte complet de la GNU GPL v3 et le crédit explicite à DroidDeck dans le README.
