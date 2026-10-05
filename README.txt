# Projet Flipper PST2A

## Prérequis & Installation

### Versions requises
- **Python** 3.12.3
- **Godot Engine** 4.6
- **MPF** 0.80
- **MPF-Monitor** 0.57.x
- **FastAPI**

### Étapes d'installation
1. Installer Python 3.12.3
2. Créer un environnement virtuel et installer MPF :

```bash
python -m venv mpfenv
mpfenv\Scripts\activate
pip install mpf
pip install mpf-monitor
pip install fastapi
```
3. Télécharger et installer Godot Engine
4. Installer le plugin MPF-GMC dans Godot et le configurer
5. Ouvrir le projet dans Godot via `project.godot`

### Ressources
- Documentation officielle MPF 0.80 : https://missionpinball.org/latest/install/
- Vidéo explicative installation : https://www.youtube.com/watch?v=GTtAwIIIN6c

---

## Lancement du projet

### Lancement standard (Toujours brancher et allumer le flipper avant démarrage)

1. Activer l'environnement virtuel :

```bash
mpfenv\Scripts\activate
```

2. Lancer MPF depuis le dossier du projet :

```bash
mpf
```

3. Lancer le projet Godot via le bouton Play

### Lancement en mode virtuel (sans machine)

```bash
mpf -x
```

Puis lancer Godot normalement. Permet de tester sans matériel connecté.

### Lancement avec MPF Monitor
Dans un second terminal :

```bash
mpf monitor
```

Permet de visualiser en temps réel les événements, variables joueur, modes actifs et états des switches.

---

## Organisation des fichiers

```
projet/
├── config/
│   ├── config.yaml                 # Config principale, relie tous les fichiers
│   ├── config_switches.yaml        # Déclaration des switches
│   ├── config_coils.yaml           # Déclaration des bobines et autofire
│   ├── config_ball_devices.yaml    # Gestion des billes (trough, plunger)
│   ├── config_flippers.yaml        # Configuration des flippers
│   ├── config_lights.yaml          # Configuration des lumières
│   ├── config_player_vars.yaml     # Variables joueur initiales
│   └── config_settings.yaml        # Paramètres du service mode
├── modes/
│   ├── attract/                    # Mode attract (écran d'accueil)
│   ├── base/                       # Mode de base, actif pendant chaque bille
│   ├── bumpers/                    # Gestion des jet bumpers
│   ├── slingshots/                 # Gestion des slingshots
│   ├── hurryup/                    # Mode hurry-up déclenché par les slingshots
│   ├── bonus/                      # Bonus de fin de bille
│   ├── high_score/                 # Saisie et affichage des high scores
│   └── service/                    # Menu service opérateur
├── sounds/                         # Sons, musiques et voix du jeu
├── medias/                         # Images et vidéos du jeu
├── slides/                         # Scènes Godot (.tscn) des slides
├── gmc.cfg                         # Configuration GMC (audio, inputs clavier)
└── project.godot                   # Fichier projet Godot
```

---

## Architecture du jeu

### Hiérarchie des modes
| Mode       | Priorité | Démarrage              | Arrêt                  |
|------------|----------|------------------------|------------------------|
| service    | 10000    | switch service         | switch service         |
| hurryup    | 1000     | start_mode_hurryup     | stop_mode_hurryup      |
| bumpers    | 200      | start_mode_bumpers     | stop_mode_bumpers      |
| slingshots | 200      | start_mode_slingshots  | stop_mode_slingshots   |
| base       | 100      | ball_starting          | ball_will_end          |
| bonus      | -        | ball_will_end          | automatique            |

### Flux d'une bille
```
ball_starting
  → mode base démarre
    → mode bumpers démarre
    → mode slingshots démarre
      → [slingshot hit] → mode hurryup démarre
      → [timer ou hit]  → mode hurryup s'arrête
  → ball_will_end
    → mode base s'arrête
    → mode bonus démarre
      → calcul et affichage du bonus
      → mode bonus s'arrête
```

---

## Notes de développement

- Les settings du service mode sont stockés comme `machine_vars` et persistent entre les sessions dans `data/machine_vars.yaml`
- Les audits sont automatiquement trackés par MPF dans `data/audits.yaml`
- En mode virtuel (`mpf -x`), les machine_vars ne persistent pas entre les sessions
- Ne jamais modifier les fichiers dans `addons/mpf-gmc/` directement — copier les scènes dans `/slides` pour les personnaliser