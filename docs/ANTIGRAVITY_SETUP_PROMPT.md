# One-Prompt Setup for Google Antigravity (Remote MCP + Skill)

> 🇬🇧 **English** below | 🇫🇷 [**Version française**](#version-française--installation-en-1-prompt-pour-antigravity)

Copy-paste the prompt below into **Google Antigravity** (works on **Linux, macOS, and Windows**).
Before sending, replace `<YOUR_MCP_SERVER_URL>` and `<YOUR_IDHALL_JWT_TOKEN>` with your own values — or leave them as placeholders and Antigravity will ask you for them.

*(To generate your personal JWT token in IDhall: **My Account → Login & Security → REST API authentication tokens**.)*

---

## English Prompt

````markdown
Automatically configure the **IDhall** remote MCP server and install the official **idhall** skill in my Antigravity environment, adapting automatically to my operating system (Linux, macOS, or Windows) without overwriting any existing configuration.

Parameters to use:
- Remote MCP server URL: `<YOUR_MCP_SERVER_URL>`
- My IDhall JWT token: `<YOUR_IDHALL_JWT_TOKEN>`

*(If either parameter is still a placeholder or missing, ask me for it first before modifying any file.)*

Steps to perform:

1. **Configure the remote `idhall` MCP server**
   - Detect my OS and locate my active Antigravity `mcp_config.json` file in my user profile (`.gemini/config/mcp_config.json` inside `$HOME` on Linux/macOS or `%USERPROFILE%` on Windows; create directories/file if needed).
   - Ensure the MCP server URL ends with `/mcp` (append `/mcp` if missing).
   - Add or update only the `mcpServers.idhall` entry (preserving all other configured MCP servers):
     ```json
     "idhall": {
       "url": "<YOUR_MCP_SERVER_URL_WITH_MCP>",
       "headers": {
         "Authorization": "Bearer <YOUR_IDHALL_JWT_TOKEN>"
       }
     }
     ```
   - Security rule: never print or log my JWT token in plain text in your response, commands, or logs.

2. **Install the official `idhall` skill**
   - Download the complete `skills/idhall/` folder (`SKILL.md` and the full `references/` subfolder) from the `main` branch of `https://github.com/smilebob/MCPIdhall` (using any tool available on my OS: `git`, `curl`, `Invoke-WebRequest`, or Python).
   - Copy it into my global Antigravity skills directory (`.gemini/config/skills/idhall/` inside my home directory), then clean up any temporary directory used.

3. **Verify the installation**
   - Check reachability of the remote server by calling `/health` on the same origin as the configured URL (expect HTTP 200).
   - Confirm that `SKILL.md` and all `references/` files (`api_cheatsheet.md`, `workflows.md`, `idhall_concepts.md`, `templates_and_errors.md`) exist in my skills directory.
   - Tell me to reload MCP servers (or restart Antigravity), then offer to run `idhall_whoami` to confirm my IDhall account is properly recognized.
````

---

## Version française — Installation en 1 prompt pour Antigravity

Copiez-collez le prompt ci-dessous dans **Google Antigravity** (compatible **Linux, macOS et Windows**).
Avant l'envoi, remplacez `<URL_SERVEUR_MCP_IDHALL>` et `<MON_JETON_JWT_IDHALL>` par vos propres valeurs — ou laissez les placeholders pour qu'Antigravity vous les demande.

*(Pour générer votre jeton JWT personnel dans IDhall : **Mon compte → Connexion et sécurité → Jetons d'authentification pour l'API REST**.)*

````markdown
Configure automatiquement le serveur MCP **IDhall** (en mode distant) ainsi que la skill **idhall** dans mon environnement Antigravity, en t'adaptant automatiquement à mon système d'exploitation (Linux, macOS ou Windows) et sans rien écraser de ma configuration existante.

Paramètres à utiliser :
- URL du serveur MCP distant : `<URL_SERVEUR_MCP_IDHALL>`
- Mon jeton JWT IDhall : `<MON_JETON_JWT_IDHALL>`

*(Si l'un de ces deux paramètres est encore un placeholder ou manquant, demande-le-moi d'abord avant de modifier quoi que ce soit.)*

Étapes à exécuter :

1. **Configurer le serveur MCP distant `idhall`**
   - Détecte mon OS et repère mon fichier `mcp_config.json` actif dans mon profil utilisateur Antigravity (sous `.gemini/config/mcp_config.json` dans mon dossier personnel : `$HOME` sous Linux/macOS ou `%USERPROFILE%` sous Windows ; crée les dossiers/fichier si nécessaire).
   - Vérifie que l'URL du serveur MCP se termine bien par `/mcp` (ajoute `/mcp` à la fin si absent).
   - Ajoute ou mets à jour uniquement l'entrée `mcpServers.idhall` (en préservant tous les autres serveurs MCP déjà présents) :
     ```json
     "idhall": {
       "url": "<URL_SERVEUR_MCP_IDHALL_AVEC_MCP>",
       "headers": {
         "Authorization": "Bearer <MON_JETON_JWT_IDHALL>"
       }
     }
     ```
   - Règle de sécurité : ne réaffiche jamais mon jeton JWT en clair dans ta réponse, tes commandes ni tes logs.

2. **Installer la skill officielle `idhall`**
   - Télécharge le dossier `skills/idhall/` complet (`SKILL.md` et tout le sous-dossier `references/`) depuis la branche `main` du dépôt GitHub `https://github.com/smilebob/MCPIdhall` (en utilisant un outil disponible sur mon OS : `git`, `curl`, `Invoke-WebRequest` ou Python).
   - Copie-le dans mon répertoire global de skills Antigravity (`.gemini/config/skills/idhall/` dans mon dossier personnel), puis supprime tout répertoire temporaire utilisé.

3. **Vérifier l'installation**
   - Teste l'accessibilité du serveur distant en appelant l'endpoint `/health` sur la même origine que l'URL configurée (code HTTP 200 attendu).
   - Vérifie que `SKILL.md` et les fichiers de `references/` (`api_cheatsheet.md`, `workflows.md`, `idhall_concepts.md`, `templates_and_errors.md`) sont bien présents dans mon dossier de skills.
   - Indique-moi de recharger les serveurs MCP (ou redémarrer Antigravity), puis propose-moi de lancer un test `idhall_whoami` pour confirmer que mon compte IDhall est bien reconnu.
````
