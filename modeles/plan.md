# Plan : strategie globale de {{NOM}}

Source of truth for the unattended sessions. Only the human edits this file.
The agent reports progress in AUTONOMOUS_PROGRESS.md, never here.

## Goal

Ecrire, etape par etape, la strategie globale complete et executable de {{NOM}} ({{SITE}}),
{{EXPLICATION}}, geree par {{GERANT}} : tout ce qui peut etre automatise l'est, en reutilisant les
harnais existants du proprietaire. Livrable : un chapitre long et source par etape, puis un livre
assemble avec l'annexe des decisions a prendre.

## Out of bounds

- Rien ne part vers l'exterieur : aucun courriel, WhatsApp, message, publication sociale, formulaire,
  inscription a un service. La strategie decrit et prepare (gabarits, scripts en brouillon), elle n'envoie pas.
- Serveurs ({{SERVEUR}}, et tout autre serveur de ~/.ssh/config) : lecture seule. Commandes de lecture
  uniquement (ls, cat, grep, psql en SELECT, git log). Aucune ecriture, aucun redemarrage, aucun deploiement,
  aucune ecriture en base, aucun fichier depose meme temporaire. Espacer les connexions SSH.
- Ne jamais afficher, copier ni ecrire la valeur d'un secret (cles, jetons, mots de passe, .env).
  Nommer l'emplacement, jamais la valeur. Le controle refuse tout motif de secret.
- Ne rien modifier hors du depot de la strategie : pas de ~/.claude, pas du coffre de notes, pas d'autres
  depots, pas de skills installes.
- Perplexity : uniquement par scripts/perplexity.sh, appels en serie (jamais en parallele), au plus 25 appels
  par session. Aucun autre service payant.
- Aucun chiffre, temoignage, statistique ou tarif invente. Chaque chiffre porte sa source (URL).
  Une estimation interne se dit hypothese, avec son raisonnement.
- Une seule etape par session : la terminer (chapitre au plancher, controle vert, commit), mettre a jour
  AUTONOMOUS_PROGRESS.md, puis finir la session. Ne pas affaiblir scripts/verifier.py ni strategie.json.
- Ni tiret cadratin, ni tiret demi-cadratin, ni emoji dans les fichiers ecrits.

## Check

The runner runs this after every session, on its own: `python3 scripts/verifier.py`

## Tasks, in order

Plancher de chaque chapitre 00 a 12 (impose par scripts/verifier.py, regle dans strategie.json) : au moins
5 000 mots, 25 URL de sources distinctes, 4 recherches brutes dans recherche/<NN>/ (fichiers .json produits
par scripts/perplexity.sh). C'est un minimum : viser 8 000 a 15 000 mots quand le sujet le porte.
Chaque chapitre suit le meme squelette : constat (ce qui existe, verifie), recherche (ce que disent
les sources), decisions proposees, automatisation (quel harnais, quel declencheur, quelle sonde),
ce que {{GERANT}} tranche, indicateurs, risques, sources.

0. **Inventaire des harnais et de {{NOM}}** : chapitres/00-inventaire-harnais.md
   Lire {{NOM}} en lecture seule sur {{SERVEUR}} ({{CHEMIN_DEPOT}} : routes, docs, scripts, plan et journal
   s'ils existent ; tables en SELECT count). Inventorier les harnais et skills du proprietaire reutilisables
   (dossiers de travail, ~/.claude/skills, depots GitHub) et ce que les autres serveurs portent de reutilisable,
   en lecture seule. Pour chaque harnais : ce qu'il fait, ou il vit, reprise telle quelle ou adaptation, effort.
   Les recherches de cette etape portent sur les outils open source qui manquent.
   Done when: le fichier existe et `python3 scripts/verifier.py` passe.

1. **Marche, cibles et positionnement** : chapitres/01-marche-positionnement.md
   Taille du marche par pays ou region prioritaire, prix pratiques, concurrents locaux et internationaux,
   cibles, cadre reglementaire du metier. Choix argumente des 3 a 5 marches de lancement.
   Done when: fichier au plancher et controle vert.

2. **Cadre legal de la prospection et des donnees** : chapitres/02-cadre-legal-prospection.md
   Prospection par courriel, messagerie et telephone, donnees des personnes, pays par pays (y compris le pays
   d'envoi). Consentement, desinscription, conservation. Regles concretes a coder dans les harnais.
   Done when: fichier au plancher et controle vert.

3. **{{ETAPE_3}}** : chapitres/03-offre.md
   Le cote offre (prestataires, fournisseurs ou production) : canaux par marche, parcours automatise de bout
   en bout sur ce qui existe deja dans {{NOM}}, relances, moissonneur, sonde, tableau de bord. Volumes cibles
   avec leur raisonnement.
   Done when: fichier au plancher et controle vert.

4. **{{ETAPE_4}}** : chapitres/04-partenaires-offre.md
   Le programme de partenaires qui alimente l'offre, ce qu'ils attendent (recherche), enrichissement de chaque
   partenaire avant contact, gabarits personnalises (langues du marche, variantes, sequence de relances),
   suivi dans l'admin, objectifs. Ecrire aussi gabarits/offre/ (fichiers de gabarits).
   Done when: fichier au plancher, au moins 6 gabarits dans gabarits/offre/, controle vert.

5. **Demande, clients et partenariats** : chapitres/05-demande-partenariats.md
   Segments de clients et prescripteurs, comment les trouver (listes, sources), quoi leur proposer, sequences
   automatisees, gabarits dans gabarits/partenaires/.
   Done when: fichier au plancher, au moins 6 gabarits dans gabarits/partenaires/, controle vert.

6. **Messagerie unifiee et suivi automatique** : chapitres/06-messagerie-unifiee.md
   Courriel, messageries, reseaux sociaux et formulaire du site dans une seule file ; tri et reponses
   automatiques ; alarme de delai ; signature {{GERANT}} ; CRM des relations ; architecture cible et ou elle
   tourne (dire la capacite de {{SERVEUR}}).
   Done when: fichier au plancher et controle vert.

7. **Base de connaissances** : chapitres/07-base-connaissances.md
   Liste exhaustive et commentee de livres, rapports, guides et cours du domaine, avec lien, licence et droit
   d'usage ; montage en RAG ; ce que chaque type de contenu y puise.
   Done when: fichier au plancher, liste dans connaissances/sources.csv (au moins 150 lignes), controle vert.

8. **Contenu et reseaux sociaux** : chapitres/08-contenu-reseaux.md
   Piliers, voix, calendrier, formats, six reseaux argumentes, production automatisee, cadence, mesure.
   Ecrire 30 exemples de publications complets dans contenus/exemples/.
   Done when: fichier au plancher, au moins 30 fichiers dans contenus/exemples/, controle vert.

9. **Referencement Google et moteurs d'IA** : chapitres/09-seo-geo.md
   A partir de l'existant (pages, sitemaps, donnees structurees) : mots cles par marche, pilote SEO,
   presence dans les reponses des moteurs d'IA, liens depuis les partenaires.
   Done when: fichier au plancher et controle vert.

10. **Publicite payante** : chapitres/10-publicite.md
    Reseaux publicitaires pertinents, ciblage, budgets d'essai, creations, mesure et regles d'arret.
    Done when: fichier au plancher et controle vert.

11. **Pilotage par {{GERANT}}** : chapitres/11-pilotage.md
    Ce que la machine fait seule, ce que {{GERANT}} tranche, tableau de bord, rituels, alarmes, indicateurs a
    30, 90 et 180 jours, budget IA et outils, organisation si l'equipe grandit.
    Done when: fichier au plancher et controle vert.

12. **Feuille de route d'execution** : chapitres/12-feuille-de-route.md
    Chantiers dans l'ordre, dependances, couts, risques, premiere semaine, premier mois, premier trimestre ;
    chaque chantier avec son critere de fin verifiable.
    Done when: fichier au plancher et controle vert.

13. **Livre assemble** : {{LIVRE}}
    Ecrire livre/parties/synthese.md (synthese de direction, 3 a 5 pages) et livre/parties/decisions.md
    (annexe des decisions a prendre, dedoublonnee), puis `python3 scripts/assembler_livre.py`.
    Done when: {{LIVRE}} existe, contient les 13 chapitres et une section « Decisions a prendre »,
    `python3 scripts/assembler_livre.py --controle` et le controle passent. Puis ecrire « Plan status: complete ».

## Notes for the agent

- {{GERANT}} gere au quotidien. Les messages types sont signes {{GERANT}} (adresse d'envoi a decider : la
  noter dans les decisions a prendre).
- Requetes SQL sur {{SERVEUR}} : par l'entree standard (`ssh {{SERVEUR}} 'psql ...' < requete.sql`), jamais en
  deposant un fichier sur le serveur.
- Perplexity : scripts/perplexity.sh <NN> <slug> "<question precise>" ; le texte rendu contient les URL des
  sources. Completer avec des pages primaires quand c'est utile.
- Ecrire en {{LANGUE}}. Citer les sources par URL dans le texte et en fin de chapitre.
