# Autonomous progress

Etat de travail des sessions autonomes de la strategie {{NOM}}. Une session neuve lit ce fichier d'abord,
apres plan.md.

- **Debut :** {{DATE}}
- **Focus :** suivre plan.md, une seule etape par session

## Prochaine action logique

Etape 0 du plan : inventaire des harnais, des moissonneurs et de {{NOM}}.

Si `git commit` refuse faute d'identite, ne pas toucher a la configuration de git : passer l'identite par les
variables `GIT_AUTHOR_NAME`, `GIT_AUTHOR_EMAIL`, `GIT_COMMITTER_NAME` et `GIT_COMMITTER_EMAIL` de la seule
commande `git commit` (reprendre celle du commit initial).

## Etapes du plan

{{TABLEAU_ETAPES}}

## Fait

## Bloque (decision humaine)

## Decisions

Le registre est `connaissances/decisions.csv` (`python3 scripts/decisions.py suivant <NN>` donne le prochain
identifiant). Ici seulement : le dernier identifiant ecrit par chaque etape, et les decisions urgentes (avant la
prochaine seance de {{GERANT}}). Ne pas recopier les questions.

## Urgences

Dettes de securite, de droit et de donnees constatees en route (constat date, chapitre, geste, qui) : l'etape 19
les reprend dans `livre/parties/urgences.md`.

## Problemes connus

## Tests et validations
