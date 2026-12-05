# Plan : strategie globale de {{NOM}}

Source of truth for the unattended sessions. Only the human edits this file.
The agent reports progress in AUTONOMOUS_PROGRESS.md, never here.

## Goal

Ecrire, etape par etape, la strategie globale complete et executable de {{NOM}} ({{SITE}}),
{{EXPLICATION}}, geree par {{GERANT}} : tout ce qui peut etre automatise l'est, par des agents autonomes
qui reutilisent les harnais et les moissonneurs existants du proprietaire et le meilleur de l'open source.
Livrable : un chapitre long et source par etape, puis un livre assemble avec l'annexe des decisions a
prendre, edite en Word et en PDF.

## Out of bounds

- Rien ne part vers l'exterieur : aucun courriel, WhatsApp, message, publication sociale, formulaire,
  inscription a un service. La strategie decrit et prepare (gabarits, scripts en brouillon), elle n'envoie pas.
- Serveurs ({{SERVEUR}}, et tout autre serveur de ~/.ssh/config) : lecture seule. Commandes de lecture
  uniquement (ls, cat, grep, psql en SELECT, git log). Aucune ecriture, aucun redemarrage, aucun deploiement,
  aucune ecriture en base, aucun fichier depose meme temporaire. Espacer les connexions SSH.
- Dossiers locaux du proprietaire ({{DOSSIERS_LOCAUX}}) : lecture seule, comme un serveur. Les bases SQLite
  s'ouvrent en `file:<chemin>?mode=ro&immutable=1`.
- Ne jamais afficher, copier ni ecrire la valeur d'un secret (cles, jetons, mots de passe, .env).
  Nommer l'emplacement, jamais la valeur. Le controle refuse tout motif de secret.
- Ne rien modifier hors du depot de la strategie : pas de ~/.claude, pas du coffre de notes, pas d'autres
  depots, pas de skills installes.
- Perplexity : uniquement par scripts/perplexity.sh, appels en serie (jamais en parallele), au plus 25 appels
  par session. GitHub : uniquement par scripts/github_inventaire.py (gratuit). Aucun autre service payant.
- Aucun chiffre, temoignage, statistique ou tarif invente. Chaque chiffre porte sa source (URL).
  Une estimation interne se dit hypothese, avec son raisonnement.
- Une seule etape par session : la terminer (chapitre au plancher, controle vert, commit), mettre a jour
  AUTONOMOUS_PROGRESS.md, puis finir la session. Ne pas affaiblir scripts/verifier.py ni strategie.json.
- Ni tiret cadratin, ni tiret demi-cadratin, ni emoji dans les fichiers ecrits.

## Check

The runner runs this after every session, on its own: `python3 scripts/verifier.py`

## Tasks, in order

Plancher de chaque chapitre 00 a 14 (impose par scripts/verifier.py, regle dans strategie.json, cles
"plancher" et "plancher_chapitres") : {{PLANCHER}}. C'est un minimum : quand le sujet le porte, depasser.
Les fichiers qu'une etape doit produire (cle "exigences") sont controles des que son chapitre existe.
Chaque chapitre suit le meme squelette : constat (ce qui existe, verifie), recherche (ce que disent
les sources), decisions proposees, automatisation (quel agent ou harnais, quel declencheur, quelle sonde),
ce que {{GERANT}} tranche, indicateurs, risques, sources.

0. **Inventaire des harnais, des moissonneurs et de {{NOM}}** : chapitres/00-inventaire-harnais.md
   Lire {{NOM}} en lecture seule sur {{SERVEUR}} ({{CHEMIN_DEPOT}} : routes, docs, scripts, plan et journal
   s'ils existent ; tables en SELECT count) et dans les dossiers locaux ({{DOSSIERS_LOCAUX}}) : chaque
   moissonneur, pipeline, minuterie et sonde qui alimente deja {{NOM}}, avec ce qu'il produit (comptes dates),
   ce qui le declenche et ce qui le surveille. Inventorier les harnais et skills du proprietaire reutilisables
   (dossiers de travail, ~/.claude/skills, depots GitHub du proprietaire) et ce que ses autres serveurs portent
   de reutilisable, en lecture seule. Pour chaque harnais : ce qu'il fait, ou il vit, reprise telle quelle ou
   adaptation, effort. Une carte d'ensemble dit comment ces pieces deviennent un seul systeme.
   Done when: le fichier existe et `python3 scripts/verifier.py` passe.

1. **Bibliotheque open source** : chapitres/01-bibliotheque-open-source.md
   Par `scripts/github_inventaire.py 01 "<requete>"`, au moins vingt requetes couvrant chaque chantier de la
   strategie (messagerie unifiee, CRM, sequences de courriel, verification d'adresses, agents navigateurs et
   remplissage de formulaires, moissonnage, RAG, generation de carrousels et de videos courtes, planification
   sociale, SEO programmatique, orchestration d'agents, tableaux de bord, helpdesk). Lire le README et la
   licence de chaque depot retenu, remplir verdict (reprendre, adapter, inspirer, ecarter) et usage dans
   connaissances/github.csv. Le chapitre dit, chantier par chantier, quoi reprendre, quoi desosser, quoi ecrire,
   et ce que chaque licence impose.
   Done when: fichier au plancher, au moins 60 depots juges dans connaissances/github.csv, controle vert.

2. **Marche, cibles et positionnement** : chapitres/02-marche-positionnement.md
   Taille du marche par pays ou region prioritaire, prix pratiques, concurrents locaux et internationaux,
   cibles, cadre reglementaire du metier. Choix argumente des 3 a 5 marches de lancement.
   Done when: fichier au plancher et controle vert.

3. **Cadre legal de la prospection et des donnees** : chapitres/03-cadre-legal-prospection.md
   Prospection par courriel, formulaire de contact, messagerie, reseaux sociaux et telephone, donnees des
   personnes, pays par pays (y compris le pays d'envoi). Consentement, desinscription, conservation, robots.txt et
   conditions des sites lus par les agents. Regles concretes a coder dans les harnais.
   Done when: fichier au plancher et controle vert.

4. **{{ETAPE_3}}** : chapitres/04-offre.md
   Le cote offre (prestataires, fournisseurs ou production) : canaux par marche, parcours automatise de bout
   en bout sur ce qui existe deja dans {{NOM}} (moissonnage, fiche, validation par l'interesse, mise en ligne,
   mise a jour), relances, sonde, tableau de bord. Volumes cibles avec leur raisonnement.
   Done when: fichier au plancher et controle vert.

5. **{{ETAPE_4}}** : chapitres/05-partenaires-offre.md
   Le programme de partenaires qui alimente l'offre, ce qu'ils gagnent (argumentaire chiffre et source), ce
   qu'ils attendent (recherche), enrichissement de chaque partenaire avant contact, gabarits personnalises
   (langues du marche, variantes, sequence de relances), suivi dans l'admin, objectifs. Ecrire gabarits/offre/.
   Done when: fichier au plancher, au moins 6 gabarits dans gabarits/offre/, controle vert.

6. **Demande, clients et partenariats** : chapitres/06-demande-partenariats.md
   Segments de clients et prescripteurs, comment les trouver (listes, sources), quoi leur proposer, sequences
   automatisees, gabarits dans gabarits/partenaires/.
   Done when: fichier au plancher, au moins 6 gabarits dans gabarits/partenaires/, controle vert.

7. **Messagerie unifiee et prise de contact multicanal** : chapitres/07-messagerie-unifiee.md
   Courriel, formulaires de contact des sites (agent navigateur, quand aucune adresse n'existe), messageries,
   reseaux sociaux et formulaire du site dans une seule file ; ordre des canaux par contact ; tri et reponses
   par agents, avec ce qui passe toujours par {{GERANT}} ; alarme de delai ; CRM des relations ; architecture
   cible et ou elle tourne (dire la capacite de {{SERVEUR}}).
   Done when: fichier au plancher et controle vert.

8. **Base de connaissances** : chapitres/08-base-connaissances.md
   Liste exhaustive et commentee de livres, rapports, guides et cours du domaine, avec lien, licence et droit
   d'usage ; montage en RAG ; ce que chaque type de contenu y puise (articles, carrousels, scripts video,
   reponses aux questions des contacts).
   Done when: fichier au plancher, au moins 150 lignes dans connaissances/sources.csv, controle vert.

9. **Contenu, reseaux sociaux et video** : chapitres/09-contenu-reseaux.md
   Piliers, voix, calendrier, formats (articles, carrousels, videos courtes, voix), six reseaux argumentes,
   production automatisee (texte, image, video, voix), cadence, mesure. Ecrire 30 exemples complets dans
   contenus/exemples/.
   Done when: fichier au plancher, au moins 30 fichiers dans contenus/exemples/, controle vert.

10. **Referencement Google et moteurs d'IA** : chapitres/10-seo-geo.md
    A partir de l'existant (pages, sitemaps, donnees structurees) : mots cles par marche, pilote SEO entierement
    automatise et ses gardes, presence dans les reponses des moteurs d'IA, liens depuis les partenaires.
    Done when: fichier au plancher et controle vert.

11. **Publicite payante** : chapitres/11-publicite.md
    Reseaux publicitaires pertinents, ciblage, budgets d'essai, creations, mesure et regles d'arret.
    Done when: fichier au plancher et controle vert.

12. **Architecture des agents autonomes** : chapitres/12-agents-autonomes.md
    L'entreprise comme systeme d'agents : chaque agent (role, entree, sortie, outils, modele, budget), les
    boucles et leur critere d'arret decidable, l'orchestration, la memoire partagee, les garde-fous (ce qu'un
    agent ne fait jamais seul), les sondes qui prouvent qu'il produit, la reprise sur panne, le cout mensuel.
    Chaque boucle relue contre ses modes d'echec (tourner a vide, tromper son verificateur, finir une
    mauvaise reponse).
    Done when: fichier au plancher et controle vert.

13. **Pilotage par {{GERANT}}** : chapitres/13-pilotage.md
    Ce que la machine fait seule, ce que {{GERANT}} tranche, tableau de bord, rituels, alarmes, indicateurs a
    30, 90 et 180 jours, budget IA et outils, organisation si l'equipe grandit.
    Done when: fichier au plancher et controle vert.

14. **Feuille de route d'execution** : chapitres/14-feuille-de-route.md
    Chantiers dans l'ordre, dependances, couts, risques, premiere semaine, premier mois, premier trimestre ;
    chaque chantier avec son critere de fin verifiable.
    Done when: fichier au plancher et controle vert.

15. **Livre assemble** : {{LIVRE}}
    Ecrire livre/parties/synthese.md (synthese de direction, 3 a 5 pages) et livre/parties/decisions.md
    (annexe des decisions a prendre, dedoublonnee), puis `python3 scripts/assembler_livre.py`.
    Done when: {{LIVRE}} existe, contient les 15 chapitres et une section « Decisions a prendre »,
    `python3 scripts/assembler_livre.py --controle` et le controle passent.

16. **Edition Word et PDF** : livre/edition/
    Si le skill `dossier` est installe, l'utiliser pour produire le livre en .docx et .pdf (page de garde,
    sommaire, en-tetes, tableaux et figures), regarder chaque page rendue avant de conclure ; sinon, le noter
    dans le journal et s'arreter. Puis ecrire « Plan status: complete ».
    Done when: livre/edition/ contient un .docx et un .pdf du livre, ou le journal dit pourquoi l'edition
    attend, et le controle passe.

## Notes for the agent

- {{GERANT}} gere au quotidien. Les messages types sont signes {{GERANT}} (adresse d'envoi a decider : la
  noter dans les decisions a prendre).
- Requetes SQL sur {{SERVEUR}} : par l'entree standard (`ssh {{SERVEUR}} 'psql ...' < requete.sql`), jamais en
  deposant un fichier sur le serveur.
- Perplexity : scripts/perplexity.sh <NN> <slug> "<question precise>" ; le texte rendu contient les URL des
  sources. Completer avec des pages primaires quand c'est utile.
- GitHub : scripts/github_inventaire.py <NN> "<requete>" ; puis lire les depots et remplir verdict et usage.
- Ecrire en {{LANGUE}}. Citer les sources par URL dans le texte et en fin de chapitre.
