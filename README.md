# Docker Health Report

Un rapport HTML autonome pour repérer les conteneurs arrêtés ou en mauvaise santé. Il indique le nombre de redémarrages et de montages sans exporter les variables d’environnement, les chemins ni les journaux.

## Essayer sans Docker

Ouvrir [preview.html](preview.html) après téléchargement ou générer un rapport avec les quatre services fictifs fournis.

```sh
python3 report.py --input demo.json --output demo.html
```

## Examiner son environnement

```sh
python3 report.py --output report.html
```

La commande utilise le contexte actif de la CLI Docker avec les droits de l’utilisateur. Elle lit la liste des conteneurs et leurs métadonnées. Le fichier de sortie doit être nouveau. Les noms sont remplacés par des numéros propres au rapport. L’option `--names` affiche les noms réels pour un usage privé.

Un service en marche sans contrôle de santé peut présenter un problème applicatif. Les redémarrages sont des compteurs cumulés. Le rapport reste un instantané. Relire les données avant tout partage, même lorsque les noms sont masqués.

## Prérequis et tests

Python 3.10 ou plus récent sur Linux ou macOS. Aucune bibliothèque Python externe à installer. Lancer les tests depuis la racine du projet.

```sh
python3 -m unittest -v
```
