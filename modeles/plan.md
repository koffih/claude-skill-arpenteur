# Plan : strategie globale de {{NOM}}

Source of truth for the unattended sessions. Only the human edits this file.
The agent reports progress in AUTONOMOUS_PROGRESS.md, never here.

## Goal

Ecrire, etape par etape, la strategie globale complete et executable de {{NOM}} ({{SITE}}),
{{EXPLICATION}}, geree par {{GERANT}} : tout ce qui peut etre automatise l'est, par des agents autonomes
qui reutilisent les harnais et les moissonneurs existants du proprietaire et le meilleur de l'open source.
Livrable : un chapitre long et source par etape, puis un livre assemble avec l'annexe des decisions a
prendre, edite en Word et en PDF.

## Directives du proprietaire

{{DIRECTIVES}}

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

Plancher de chaque chapitre 00 a 18 (impose par scripts/verifier.py, regle dans strategie.json, cles
"plancher" et "plancher_chapitres") : {{PLANCHER}}. C'est un minimum : quand le sujet le porte, depasser.
Les fichiers qu'une etape doit produire (cle "exigences") sont controles des que son chapitre existe.
Chaque chapitre suit le meme squelette : constat (ce qui existe, verifie), recherche (ce que disent
les sources), decisions proposees, automatisation (quel agent ou harnais, quel declencheur, quelle sonde),
ce que {{GERANT}} tranche, indicateurs, risques, sources.

Ambition : couvrir absolument tous les aspects de la vie d'un produit sur le web aujourd'hui, avec les outils
les plus puissants et les plus agressifs disponibles, dans le respect de la loi. L'etape 1 (l'arbre) est le
filet : chaque branche de l'arbre doit etre traitee par un chapitre, et l'etape 19 le verifie.

0. **Inventaire des harnais, des moissonneurs et de {{NOM}}** : chapitres/00-inventaire-harnais.md
   Lire {{NOM}} en lecture seule sur {{SERVEUR}} ({{CHEMIN_DEPOT}} : routes, docs, scripts, plan et journal
   s'ils existent ; tables en SELECT count ; crontab et minuteries du serveur) et dans les dossiers locaux
   ({{DOSSIERS_LOCAUX}}) : chaque moissonneur, pipeline, minuterie, tache de nuit et sonde qui alimente deja
   {{NOM}}, avec ce qu'il produit (comptes dates), ce qui le declenche, a quelle heure, et ce qui le surveille.
   Lire aussi connaissances/decouverte.md (ecrit a l'initialisation : dossiers, minuteries, notes du coffre,
   skills qui nomment {{NOM}}) et le verifier. Inventorier les harnais et skills du proprietaire reutilisables
   (~/.claude/skills, /opt/brain/Skills, dossiers de travail, depots GitHub du proprietaire, autres serveurs en
   lecture seule) : pilote SEO, banc d'audit, moteur d'acquisition, atelier video, planificateur social,
   skills LinkedIn, recherche d'images, redaction locale, transcription video, passerelles de messagerie,
   guichet des modeles, rapport du matin. Pour chaque harnais : ce qu'il fait, ou il vit, reprise telle quelle
   ou adaptation, effort. Une carte d'ensemble (avec l'horaire des taches de nuit) dit comment ces pieces
   deviennent un seul systeme.
   Done when: le fichier existe et `python3 scripts/verifier.py` passe.

1. **L'arbre du cycle de vie du produit web** : chapitres/01-arbre-cycle-de-vie.md
   Ratisser l'arbre complet de ce qui fait vivre un produit sur le web en 2026, sans se limiter a ce que
   {{GERANT}} a cite : marque, marche, offre, prix et monetisation, acquisition (SEO, moteurs d'IA, contenu,
   reseaux sociaux un par un, video, podcast, newsletter, publicite, relations presse, influence, affiliation,
   parrainage, communaute, evenements, partenariats, annuaires et places de marche, fiches locales, avis et
   reputation, applications mobiles et magasins), conversion (parcours, pages, tests, paiement), activation,
   retention et cycle de vie client (courriel, notifications, CRM), support et service client, retours des
   utilisateurs et feuille de route produit, internationalisation et traduction, accessibilite, donnees et
   analytique, qualite des donnees, infrastructure, exploitation, maintenance, sauvegardes, surveillance,
   securite, performance, couts, juridique et conformite, finance, facturation et taxes, organisation et
   agents, veille concurrentielle. Ecrire connaissances/arbre.csv (colonnes : branche, rameau, question,
   etat_actuel, chapitre, priorite), chaque rameau affecte a un chapitre de ce plan ; un rameau qui ne rentre
   dans aucun chapitre est signale dans le chapitre et traite dans le chapitre le plus proche.
   Done when: fichier au plancher, au moins 150 rameaux dans connaissances/arbre.csv, controle vert.

2. **Bibliotheque open source** : chapitres/02-bibliotheque-open-source.md
   Par `scripts/github_inventaire.py 02 "<requete>"`, au moins vingt-cinq requetes couvrant chaque branche de
   l'arbre (messagerie unifiee, CRM, sequences de courriel, verification d'adresses, agents navigateurs et
   remplissage de formulaires, moissonnage, RAG, generation de carrousels, de videos courtes et de voix,
   planification sociale, SEO programmatique, analytique, tests A/B, helpdesk, orchestration d'agents,
   surveillance, tableaux de bord). Lire le README et la licence de chaque depot retenu, remplir verdict
   (reprendre, adapter, inspirer, ecarter) et usage dans connaissances/github.csv. Le chapitre dit, branche par
   branche, quoi reprendre, quoi desosser, quoi ecrire, et ce que chaque licence impose.
   Done when: fichier au plancher, au moins 80 depots juges dans connaissances/github.csv, controle vert.

3. **Marche, cibles et positionnement** : chapitres/03-marche-positionnement.md
   Taille du marche par pays ou region prioritaire, prix pratiques, concurrents locaux et internationaux,
   cibles, cadre reglementaire du metier. Choix argumente des 3 a 5 marches de lancement ou de conquete.
   Done when: fichier au plancher et controle vert.

4. **Cadre legal de la prospection, des donnees et du contenu** : chapitres/04-cadre-legal.md
   Prospection par courriel, formulaire de contact, messagerie, reseaux sociaux et telephone, donnees des
   personnes, pays par pays (y compris le pays d'envoi). Consentement, desinscription, conservation, robots.txt et
   conditions des sites lus par les agents, droit d'auteur des contenus repris (livres, images, videos, avis),
   contenu genere par IA et son etiquetage, conditions des plateformes sociales. Regles concretes a coder.
   Done when: fichier au plancher et controle vert.

5. **{{ETAPE_3}}** : chapitres/05-offre.md
   Le cote offre (prestataires, fournisseurs ou production) : canaux par marche, parcours automatise de bout
   en bout sur ce qui existe deja dans {{NOM}} (moissonnage, fiche, validation par l'interesse, mise en ligne,
   mise a jour), relances, sonde, tableau de bord. Volumes cibles avec leur raisonnement.
   Done when: fichier au plancher et controle vert.

6. **{{ETAPE_4}}** : chapitres/06-partenaires-offre.md
   Le programme de partenaires qui alimente l'offre, ce qu'ils gagnent (argumentaire chiffre et source), ce
   qu'ils attendent (recherche), enrichissement de chaque partenaire avant contact, gabarits personnalises
   (langues du marche, variantes, sequence de relances), suivi dans l'admin, objectifs. Ecrire gabarits/offre/.
   Done when: fichier au plancher, au moins 6 gabarits dans gabarits/offre/, controle vert.

7. **Demande, clients et partenariats** : chapitres/07-demande-partenariats.md
   Segments de clients et prescripteurs, comment les trouver (listes, sources), quoi leur proposer, sequences
   automatisees, gabarits dans gabarits/partenaires/.
   Done when: fichier au plancher, au moins 6 gabarits dans gabarits/partenaires/, controle vert.

8. **Strategie marketing, marque et croissance** : chapitres/08-marketing-croissance.md
   Plateforme de marque (promesse, voix, identite, messages par cible), boucles de croissance (ce que chaque
   utilisateur ramene), parrainage, affiliation, ambassadeurs et influence, communaute (groupes, forums,
   serveurs), relations presse et medias, evenements, fiches locales et annuaires, avis et reputation,
   newsletter et marketing du cycle de vie (bienvenue, activation, relance, reconquete), CRM marketing,
   coups d'eclat et campagnes saisonnieres, veille concurrentielle automatisee. Reprendre le moteur
   d'acquisition du proprietaire s'il existe (goulot mesure, paris bornes, bilan hebdomadaire).
   Done when: fichier au plancher et controle vert.

9. **Messagerie unifiee et prise de contact multicanal** : chapitres/09-messagerie-unifiee.md
   Courriel, formulaires de contact des sites (agent navigateur, quand aucune adresse n'existe), messageries,
   reseaux sociaux et formulaire du site dans une seule file ; ordre des canaux par contact ; tri et reponses
   par agents, avec ce qui passe toujours par {{GERANT}} ; alarme de delai ; CRM des relations ; architecture
   cible et ou elle tourne (dire la capacite de {{SERVEUR}}).
   Done when: fichier au plancher et controle vert.

10. **Base de connaissances** : chapitres/10-base-connaissances.md
    Liste exhaustive et commentee de livres, rapports, guides, cours, videos, podcasts et jeux de donnees du
    domaine, avec lien, licence et droit d'usage ; contenus trouves sur le web qu'on a le droit de reprendre ou
    de citer ; montage en RAG ; ce que chaque type de contenu y puise (articles, carrousels, scripts video,
    newsletters, reponses aux questions des contacts).
    Done when: fichier au plancher, au moins 200 lignes dans connaissances/sources.csv, controle vert.

11. **Usine a contenus et tous les reseaux sociaux** : chapitres/11-usine-contenus-reseaux.md
    Generation de contenu a partir des livres, de la base de connaissances et des contenus trouves (transformer
    un livre ou une video en articles, carrousels, fils, videos courtes, newsletters), tous les types de contenu
    (article, guide, carrousel, video courte, video longue, direct, podcast, newsletter, infographie, quiz,
    livre blanc, contenu des utilisateurs), et tous les reseaux pertinents un par un (au minimum Instagram,
    TikTok, Facebook, YouTube et Shorts, LinkedIn, X, Pinterest, Threads, Bluesky, Reddit, WhatsApp et ses
    chaines, Telegram, Snapchat, Google Business Profile), avec pour chacun : usage par marche, format, cadence,
    API de publication et ses limites, harnais de production et de planification. Piliers, voix, calendrier,
    reprise des harnais existants (atelier video, planificateur social, skills de redaction), mesure.
    Ecrire au moins 40 exemples complets dans contenus/exemples/, couvrant au moins 12 reseaux ou formats.
    Done when: fichier au plancher, au moins 40 fichiers dans contenus/exemples/, controle vert.

12. **Referencement Google et moteurs d'IA** : chapitres/12-seo-geo.md
    Partir de l'existant : moteur SEO du proprietaire (pilote, banc d'audit, enquetes, plans et decisions en
    cours, minuteries), pages, sitemaps, donnees structurees, etat d'indexation mesure. Mots cles par marche,
    pilote SEO entierement automatise et ses gardes, presence dans les reponses des moteurs d'IA, liens
    editoriaux et depuis les partenaires, SEO local, SEO des applications.
    Done when: fichier au plancher et controle vert.

13. **Publicite payante** : chapitres/13-publicite.md
    Reseaux publicitaires pertinents, ciblage, budgets d'essai, creations generees, mesure et regles d'arret.
    Done when: fichier au plancher et controle vert.

14. **Produit, monetisation, conversion et retention** : chapitres/14-produit-monetisation.md
    Offre payante et prix (abonnements, commissions, services), paiement, parcours d'inscription et
    d'activation, pages qui convertissent et tests A/B, analytique produit, notifications, application mobile,
    support et service client par agents, retours des utilisateurs et vote des fonctionnalites, feuille de
    route produit, internationalisation et traduction, accessibilite.
    Done when: fichier au plancher et controle vert.

15. **Exploitation, maintenance, securite et couts** : chapitres/15-exploitation-maintenance.md
    Infrastructure et capacite, surveillance et sondes, sauvegardes prouvees, securite (serveur, base, code,
    secrets), mises a jour des dependances, performance et Core Web Vitals, qualite des donnees, gestion des
    incidents, couts mensuels (serveurs, modeles, API, outils), conformite courante, comptabilite et taxes a
    automatiser. Reprendre les harnais d'audit et de nettoyage du proprietaire.
    Done when: fichier au plancher et controle vert.

16. **Architecture des agents autonomes** : chapitres/16-agents-autonomes.md
    L'entreprise comme systeme d'agents : chaque agent (role, entree, sortie, outils, modele, budget), les
    boucles et leur critere d'arret decidable, l'orchestration, la memoire partagee, les garde-fous (ce qu'un
    agent ne fait jamais seul), les sondes qui prouvent qu'il produit, la reprise sur panne, le cout mensuel,
    l'horaire (ce qui tourne la nuit, ce qui tourne le jour, sans collision avec l'existant).
    Chaque boucle relue contre ses modes d'echec (tourner a vide, tromper son verificateur, finir une
    mauvaise reponse).
    Done when: fichier au plancher et controle vert.

17. **Pilotage par {{GERANT}}** : chapitres/17-pilotage.md
    Ce que la machine fait seule, ce que {{GERANT}} tranche, tableau de bord, rituels, alarmes, indicateurs a
    30, 90 et 180 jours, budget IA et outils, organisation si l'equipe grandit.
    Done when: fichier au plancher et controle vert.

18. **Feuille de route d'execution** : chapitres/18-feuille-de-route.md
    Chantiers dans l'ordre, dependances, couts, risques, premiere semaine, premier mois, premier trimestre ;
    chaque chantier avec son critere de fin verifiable.
    Done when: fichier au plancher et controle vert.

19. **Livre assemble et controle de couverture** : {{LIVRE}}
    Relire connaissances/arbre.csv : chaque rameau doit etre traite dans le chapitre qui lui est affecte ;
    ecrire la colonne couvert (oui, ou la section qui manque) et completer les chapitres trop minces. Ecrire
    livre/parties/synthese.md (synthese de direction, 3 a 5 pages) et livre/parties/decisions.md (annexe des
    decisions a prendre, dedoublonnee), puis `python3 scripts/assembler_livre.py`.
    Done when: {{LIVRE}} existe, contient les 19 chapitres et une section « Decisions a prendre »,
    `python3 scripts/assembler_livre.py --controle` et le controle passent.

20. **Edition Word et PDF** : livre/edition/
    Si le skill `dossier` est installe, l'utiliser pour produire le livre en .docx et .pdf (page de garde,
    sommaire, en-tetes, tableaux et figures), regarder chaque page rendue avant de conclure ; sinon, le noter
    dans le journal et s'arreter.
    Done when: livre/edition/ contient un .docx et un .pdf du livre, ou le journal dit pourquoi l'edition
    attend, et le controle passe.

21. **Retour d'experience pour arpenteur** : retour-arpenteur.md
    Ce que la methode a oublie ou mal cadre pour ce produit (rameaux de l'arbre ajoutes en route, etapes trop
    larges ou trop etroites, recherches inutiles, lecons payees), ecrit comme des propositions precises de
    modification du skill (fichier, section, texte). Les sessions ne modifient pas le skill : un humain ou
    l'agent principal les reporte. Puis ecrire « Plan status: complete ».
    Done when: retour-arpenteur.md existe et le controle passe.

## Notes for the agent

- {{GERANT}} gere au quotidien. Les messages types sont signes {{GERANT}} (adresse d'envoi a decider : la
  noter dans les decisions a prendre).
- Requetes SQL sur {{SERVEUR}} : par l'entree standard (`ssh {{SERVEUR}} 'psql ...' < requete.sql`), jamais en
  deposant un fichier sur le serveur.
- Perplexity : scripts/perplexity.sh <NN> <slug> "<question precise>" ; le texte rendu contient les URL des
  sources. Completer avec des pages primaires quand c'est utile.
- GitHub : scripts/github_inventaire.py <NN> "<requete>" ; puis lire les depots et remplir verdict et usage.
- Ecrire en {{LANGUE}}. Citer les sources par URL dans le texte et en fin de chapitre.
