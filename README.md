# Droi Desktop

Droi exécute Ubuntu avec **KDE Plasma** (« Aurora ») sur Android ARM64, sans root Android.

Le projet est une surcouche de [DroidDeck](https://github.com/Droid-Deck/DroidDeck) (SteamOS sur Android), utilisé à la révision épinglée [`d38fd373f0caf6574458abc574640f2d961d09d9`](https://github.com/Droid-Deck/DroidDeck/tree/d38fd373f0caf6574458abc574640f2d961d09d9). DroidDeck et Droi sont publiés sous [GNU GPL v3](LICENSE). Les patchs Droi (`patches/android.patch`, `patches/linux.patch`, `chatgpt-proot.patch`) et les sources propres à Droi (scripts Linux, classes Android, tests et workflows) s’appliquent à ce moteur. Merci aux auteurs de DroidDeck.

L’historique détaillé des évolutions se trouve dans le [CHANGELOG](CHANGELOG.md).

## Installation

Téléchargez l’APK ARM64 depuis les [GitHub Releases](https://github.com/Jfdedit3/Droi/releases). Android 8.0 ou ultérieur est requis. Chaque release joint aussi une archive source (`Droi-Desktop-source.tar.gz`) et un fichier `SOURCES.txt` qui indiquent le commit Droi, la révision DroidDeck et les patchs utilisés.

Dans Paramètres, Droi indique la version installée et les mises à jour disponibles. Le téléchargement automatique est activé par défaut et peut être désactivé. Avant installation, Droi contrôle la taille, le SHA-256, le nom de paquet, le code de version et le certificat de signature. Android confirme l’installation. Ne désinstallez pas l’ancienne application : les données Ubuntu sont conservées par une mise à jour compatible.

## Bureau

Le bureau par défaut est **KDE Plasma 6** personnalisé (profil Aurora) : KWin/Wayland, panneau flottant centré, plasmoid Droi Start, fond Aurora et style Breeze Dark. Les raccourcis Brave, ChatGPT, Steam, Dolphin, Konsole, Droi Update, OpenCode et Game Downloader sont proposés.

L’ancien shell Droi (GTK/X11, menu Démarrer et barre des tâches) reste le **secours** si Plasma ne démarre pas. Fermez puis rouvrez Ubuntu après une mise à jour d’APK pour prendre en compte les scripts embarqués.

Au lancement, Droi peut demander l’accès aux fichiers partagés Android (tous les fichiers sur Android 11 et suivants). Un refus laisse Ubuntu utilisable avec ses fichiers privés. Le stockage partagé accessible est exposé sous `/sdcard` et `/storage/emulated/0`, sans contourner les restrictions Android.

## Applications installées par défaut

Au premier démarrage, Droi ouvre une configuration automatique : mise à jour des dépôts et des paquets Ubuntu (sans suppression ni changement de version majeure), installation des dépendances de bureau, puis Brave, ChatGPT Desktop et OpenCode. Les installations déjà réussies ne sont pas refaites. Firefox et les profils existants sont conservés. Journal : `~/.cache/droi/first-setup.log`. Reprise : `droi-apps setup`.

Dans Konsole :

```bash
droi-apps status
droi-apps install chatgpt latest
droi-apps install chatgpt VERSION SHA256 [FICHIER_DEB]
droi-apps install opencode latest
droi-apps install opencode VERSION
droi-apps install brave latest
droi-apps install brave VERSION
droi-doctor
```

Pour ChatGPT, remplacez VERSION et SHA256 par une version et une empreinte obtenues d’une source de confiance. Sans fichier DEB local, Droi télécharge le paquet ARM64 officiel et refuse une version ou une empreinte différente. Les mises à jour suivantes peuvent passer par le dépôt APT signé configuré par le paquet.

Pour Brave, Droi configure le [dépôt APT officiel signé](https://brave.com/linux/), installe le paquet ARM64 et définit Brave comme navigateur par défaut.

Pour OpenCode, Droi télécharge l’installateur officiel `https://opencode.ai/v2/install`, **vérifie son SHA-256**, puis l’exécute avec `--no-modify-path` dans un HOME temporaire. Le binaire natif est testé avant d’être installé dans `~/.opencode/bin/opencode`. N’exécutez pas un script d’installation non vérifié : passez toujours par `droi-apps`, qui contrôle l’empreinte avant l’exécution. L’empreinte actuellement épinglée de l’installateur est `b60226508704fc97d7b9d12ae6d4a6f819dfe02b22c190a0425c14ef632b056b`. Si OpenCode publie un nouvel installateur, il faudra mettre à jour cette empreinte dans `linux/droi-apps` après l’avoir recalculée sur le fichier officiel.

PRoot n’est pas une frontière de sécurité. Sous PRoot en root, le lancement de Brave ou ChatGPT sans sandbox Chromium exige une confirmation explicite (mémorisable par application avec « Autoriser et mémoriser »). Réinitialisation : `droi-apps reset-sandbox chatgpt` ou `droi-apps reset-sandbox brave`.

`droi-doctor` vérifie des appels système, SQLite et, si présent, Codex dans un dossier temporaire isolé. Le diagnostic CI ARM64 ne remplace pas un test sur le téléphone.

## Mises à jour

**Droi Update** (menu Démarrer) actualise les dépôts et installe les mises à jour Ubuntu et APT compatibles (Brave, ChatGPT si son dépôt est configuré), ainsi qu’OpenCode s’il est déjà installé, toujours avec l’installateur épinglé. Les paquets qui nécessitent une suppression restent en attente. Aucun changement de version majeure d’Ubuntu ni mise à jour Android silencieuse. Journal : `~/.cache/droi/system-update.log`. Le programme compare aussi la version APK à la dernière release.

Avant d’ouvrir Ubuntu, le lanceur Android peut vérifier et télécharger un APK plus récent. La signature reste vérifiée et Android demande confirmation. En cas d’échec réseau, vous pouvez réessayer ou continuer hors ligne.

Les scripts Droi sont embarqués dans l’APK et recopiés dans une installation Ubuntu existante lorsque l’identité de l’APK change.

## Programmes Windows, Steam et jeux

Les EXE et MSI sont associés à Droi Wine / Proton dans KDE. Fermez Ubuntu pour installer ou choisir Proton dans Composants, puis redémarrez Ubuntu. En terminal : `droi-windows "/chemin/Programme.exe"`. `droi-windows --list` liste les moteurs détectés. Les préfixes et options de DroidDeck sont réutilisés ; Wine système sert de repli. Exécutez uniquement des fichiers de confiance. La compatibilité x86/x64 dépend du moteur installé.

Des profils graphiques (Performance, Compatibilité, Automatique), un mode diagnostic, une préparation de préfixe (`--prepare`), un verrou anti-double lancement et un gestionnaire de processus Wine sont documentés dans le [CHANGELOG](CHANGELOG.md) et via `droi-windows --help` s’il est disponible. Exemples : `droi-windows --graphics compatibility "/chemin/jeu.exe"`, `droi-windows --processes`.

Le **Droi Game Downloader** (menu Démarrer) installe à la demande SteamRE DepotDownloader 3.4.0 ARM64 depuis sa release GitHub épinglée. Le téléchargement est contrôlé par la taille **et** le SHA-256 `d9fb612ccebc1db8eeea3b4045d2221ec70431381393ce908fb72f01d4f9c812`. Saisissez un AppID ou un lien Steam. La connexion QR ou identifiant / Steam Guard se fait dans le terminal ; Droi ne stocke pas le mot de passe. Les jeux vont dans `~/.local/share/droi/games/<appid>`. Ils ne sont pas enregistrés automatiquement dans Steam.

## Compilation

Il n’y a pas de projet Gradle autonome dans ce dépôt. Le workflow [Build Droi APK](.github/workflows/build-apk.yml) clone DroidDeck à la révision épinglée, applique les patchs, installe les sources Droi, compile l’APK `assembleRelease` et, sur `main`, publie une release. Le code de version est monotone (`1000` + numéro de run). Java 17, le NDK épinglé par DroidDeck et Gradle 8.10.2 sont utilisés en CI.

Les changements limités à `README.md`, `CHANGELOG.md`, `LICENSE` ou `.gitignore` ne déclenchent pas le workflow, afin d’éviter des builds et des publications inutiles. Sur une pull request, seuls les contrôles de scripts, tests et patchs sont exécutés ; la compilation complète et la publication restent réservées à `main`.

Un artefact optionnel `Droi-Linux-Hotfix` permet de tester un correctif de scripts Linux sans attendre l’APK. Utilisez uniquement l’artefact de ce dépôt et d’un commit de confiance : le manifeste contrôle le transfert, pas l’identité d’un signataire.

## Licence

[GNU General Public License v3.0](LICENSE). Droi inclut et modifie DroidDeck, © ses auteurs, également sous GPL v3. Le code correspondant à chaque APK publié est fourni avec la release et dans ce dépôt.
