# One-Prompt Setup for Google Antigravity (Remote MCP + Skill)

> 🇬🇧 **English** below | 🇫🇷 [**Version française**](#version-française--installation-en-1-prompt-pour-antigravity)

Copy-paste the prompt below into **Google Antigravity** (works on **Linux, macOS, and Windows**).
Replace `<YOUR_MCP_SERVER_URL>` with your team's remote MCP server URL.
For privacy, **you do not need to paste your IDhall JWT token in the prompt**: leave `<YOUR_IDHALL_JWT_TOKEN>` untouched and Antigravity will complete the entire setup and show you the exact file and line where to paste your token locally.

---

## English Prompt

````markdown
Automatically configure the **IDhall** remote MCP server and install the official **idhall** skill in my Antigravity environment, adapting automatically to my operating system (Linux, macOS, or Windows) without overwriting any existing configuration.

Parameters:
- Remote MCP server URL: `<YOUR_MCP_SERVER_URL>`
- IDhall JWT token (optional — recommended to leave as placeholder for privacy): `<YOUR_IDHALL_JWT_TOKEN>`

*(If `<YOUR_MCP_SERVER_URL>` is still a placeholder or missing, ask me for the server URL first before modifying any file. Do NOT ask me to paste my JWT token into the chat if it is omitted or left as a placeholder.)*

Steps to perform:

1. **Configure the remote `idhall` MCP server**
   - Detect my OS and locate my active Antigravity `mcp_config.json` file in my user profile (`.gemini/config/mcp_config.json` inside `$HOME` on Linux/macOS or `%USERPROFILE%` on Windows; create directories/file if needed).
   - Ensure the MCP server URL ends with `/mcp` (append `/mcp` if missing).
   - Check whether a real JWT token was provided above or if it is empty / still `<YOUR_IDHALL_JWT_TOKEN>`:
     - **If a real token was provided**: write `"Authorization": "Bearer <provided_token>"` into `mcpServers.idhall.headers`. Never print or log the token in plain text in your response, commands, or logs.
     - **If no real token was provided**: write `"Authorization": "Bearer <YOUR_IDHALL_JWT_TOKEN>"` as a placeholder and continue the installation without asking for the token in chat.
   - Add or update only the `mcpServers.idhall` entry (preserving all other configured MCP servers):
     ```json
     "idhall": {
       "url": "<YOUR_MCP_SERVER_URL_WITH_MCP>",
       "headers": {
         "Authorization": "Bearer <YOUR_IDHALL_JWT_TOKEN>"
       }
     }
     ```

2. **Install the official `idhall` skill**
   - Download the complete `skills/idhall/` folder (`SKILL.md` and the full `references/` subfolder) from the `main` branch of `https://github.com/smilebob/MCPIdhall` (using any tool available on my OS: `git`, `curl`, `Invoke-WebRequest`, or Python).
   - Copy it into my global Antigravity skills directory (`.gemini/config/skills/idhall/` inside my home directory), then clean up any temporary directory used.

3. **Verify the installation & guide final token setup**
   - Check reachability of the remote server by calling `/health` on the same origin as the configured URL (expect HTTP 200).
   - Confirm that `SKILL.md` and all `references/` files (`api_cheatsheet.md`, `workflows.md`, `idhall_concepts.md`, `templates_and_errors.md`) exist in my skills directory.
   - **If no token was provided in this prompt**, end with clear step-by-step instructions explaining:
     1. Where to generate a personal JWT token in IDhall (**My Account → Login & Security → REST API authentication tokens**).
     2. The exact local file path of my `mcp_config.json` to open in an editor.
     3. That I need to replace `<YOUR_IDHALL_JWT_TOKEN>` in `"Authorization": "Bearer <YOUR_IDHALL_JWT_TOKEN>"` and save the file.
   - Finally, tell me to reload MCP servers (or restart Antigravity) and offer to run `idhall_whoami` to confirm my IDhall account is properly recognized.
````

---

## Version française — Installation en 1 prompt pour Antigravity

Copiez-collez le prompt ci-dessous dans **Google Antigravity** (compatible **Linux, macOS et Windows**).
Remplacez `<URL_SERVEUR_MCP_IDHALL>` par l'adresse du serveur MCP distant de votre équipe.
Par mesure de confidentialité, **vous n'êtes pas obligé de coller votre jeton JWT IDhall dans le prompt** : laissez `<MON_JETON_JWT_IDHALL>` tel quel, Antigravity terminera toute l'installation et vous indiquera à la fin le fichier exact et la ligne où coller votre jeton localement.

````markdown
Configure automatiquement le serveur MCP **IDhall** (en mode distant) ainsi que la skill **idhall** dans mon environnement Antigravity, en t'adaptant automatiquement à mon système d'exploitation (Linux, macOS ou Windows) et sans rien écraser de ma configuration existante.

Paramètres :
- URL du serveur MCP distant : `<URL_SERVEUR_MCP_IDHALL>`
- Jeton JWT IDhall (optionnel — recommandé de laisser le placeholder pour confidentialité) : `<MON_JETON_JWT_IDHALL>`

*(Si `<URL_SERVEUR_MCP_IDHALL>` est encore un placeholder ou manquant, demande-moi d'abord l'URL du serveur avant de modifier quoi que ce soit. En revanche, NE ME DEMANDE PAS de coller mon jeton JWT dans le chat s'il est absent ou laissé en placeholder.)*

Étapes à exécuter :

1. **Configurer le serveur MCP distant `idhall`**
   - Détecte mon OS et repère mon fichier `mcp_config.json` actif dans mon profil utilisateur Antigravity (sous `.gemini/config/mcp_config.json` dans mon dossier personnel : `$HOME` sous Linux/macOS ou `%USERPROFILE%` sous Windows ; crée les dossiers/fichier si nécessaire).
   - Vérifie que l'URL du serveur MCP se termine bien par `/mcp` (ajoute `/mcp` à la fin si absent).
   - Détecte si un vrai jeton JWT a été collé ci-dessus ou s'il est vide / resté à `<MON_JETON_JWT_IDHALL>` :
     - **Si un vrai jeton a été fourni** : renseigne `"Authorization": "Bearer <jeton_fourni>"` dans `mcpServers.idhall.headers`. Ne réaffiche jamais mon jeton JWT en clair dans ta réponse, tes commandes ni tes logs.
     - **Si aucun jeton n'a été fourni** : laisse `"Authorization": "Bearer <MON_JETON_JWT_IDHALL>"` en placeholder et poursuis toute l'installation sans me demander le jeton dans le chat.
   - Ajoute ou mets à jour uniquement l'entrée `mcpServers.idhall` (en préservant tous les autres serveurs MCP déjà présents) :
     ```json
     "idhall": {
       "url": "<URL_SERVEUR_MCP_IDHALL_AVEC_MCP>",
       "headers": {
         "Authorization": "Bearer <MON_JETON_JWT_IDHALL>"
       }
     }
     ```

2. **Installer la skill officielle `idhall`**
   - Télécharge le dossier `skills/idhall/` complet (`SKILL.md` et tout le sous-dossier `references/`) depuis la branche `main` du dépôt GitHub `https://github.com/smilebob/MCPIdhall` (en utilisant un outil disponible sur mon OS : `git`, `curl`, `Invoke-WebRequest` ou Python).
   - Copie-le dans mon répertoire global de skills Antigravity (`.gemini/config/skills/idhall/` dans mon dossier personnel), puis supprime tout répertoire temporaire utilisé.

3. **Vérifier l'installation et guider la saisie du jeton si absent**
   - Teste l'accessibilité du serveur distant en appelant l'endpoint `/health` sur la même origine que l'URL configurée (code HTTP 200 attendu).
   - Vérifie que `SKILL.md` et les fichiers de `references/` (`api_cheatsheet.md`, `workflows.md`, `idhall_concepts.md`, `templates_and_errors.md`) sont bien présents dans mon dossier de skills.
   - **Si aucun jeton n'a été collé dans ce prompt**, termine par des instructions claires expliquant à l'utilisateur :
     1. Où générer son jeton JWT personnel dans IDhall (**Mon compte → Connexion et sécurité → Jetons d'authentification pour l'API REST**).
     2. Le chemin exact du fichier `mcp_config.json` local à ouvrir dans un éditeur.
     3. Qu'il doit remplacer `<MON_JETON_JWT_IDHALL>` dans `"Authorization": "Bearer <MON_JETON_JWT_IDHALL>"` puis enregistrer le fichier.
   - Enfin, indique-moi de recharger les serveurs MCP (ou redémarrer Antigravity) puis propose-moi de lancer un test `idhall_whoami` pour confirmer que mon compte IDhall est bien reconnu.
````
