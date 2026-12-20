# Stav projektu

## Obsah

- [LangSmith a předplatné](#langsmith-a-předplatné)
  - [Akce na LangSmith Plus](#akce-na-langsmith-plus)
  - [Zrušení tarifu Plus](#zrušení-tarifu-plus)
- [Cloudový sandbox](#cloudový-sandbox)
- [Fakturoid MCP](#fakturoid-mcp)
  - [Jak připojení v budoucnu obnovit](#jak-připojení-v-budoucnu-obnovit)
    - [Ruční přihlášení z PowerShellu](#ruční-přihlášení-z-powershellu)
  - [Ověření a ukončení](#ověření-a-ukončení)

## LangSmith a předplatné

- **Vývoj pro kurz.** Organizaci **Personal** ponecháme na tarifu **Developer**. Agent `design-studio` poběží lokálně přes `mda dev` a pro odpovědi bude volat Claude přes API. Cvičení s hostovaným nasazením `mda deploy` přeskočíme. [Lokální vývoj Managed Agents](https://docs.langchain.com/langsmith/python/managed-agents-quickstart)
- **Případná zkouška Plus.** Pod stejným účtem lze založit další organizaci přes nabídku organizací a volbu **+ Create organization**. Pro sdílenou organizaci LangSmith vyžaduje nastavení fakturace a platební kartu. Plus lze aktivovat v nové organizaci a později se pod stejným účtem přepnout zpět do **Personal**. [Vytvoření organizace](https://docs.langchain.com/langsmith/set-up-hierarchy)

### Akce na LangSmith Plus

Ověřeno **20. prosince 2026**. LangChain nabízí novým předplatitelům Plus **první místo zdarma do 31. prosince 2026**. Běžná cena je **39 USD za místo měsíčně**. Spotřeba nad rámec tarifu se může účtovat zvlášť. Před aktivací si v nastavení fakturace vybrané organizace ověř, že se na ni akce vztahuje, a zkontroluj datum první platby. [Oznámení akce](https://www.langchain.com/blog/langsmith-managed-agents) · [Ceník LangSmith](https://www.langchain.com/pricing)

### Zrušení tarifu Plus

Plus lze zrušit už v prvním fakturačním období. V organizaci s tarifem Plus otevři **Settings → Usage and Billing → Plans and Billing** a zvol **Cancel Subscription** před dalším obnovením. Pokud využíváš akci jen do konce prosince, zruš Plus před obnovením na leden a ověř datum ukončení v potvrzení. Přístup k Plus zůstává aktivní do konce aktuálního fakturačního období. Organizace se automaticky nevrátí na Developer. Pokud byl Plus aktivovaný v samostatné organizaci, můžeš pod stejným účtem dál používat **Personal**. [Návod ke zrušení](https://support.langchain.com/articles/9746887421-how-do-i-cancel-my-langsmith-subscription)

## Cloudový sandbox

Ověřeno **20. prosince 2026** v organizaci **Personal**, workspace **Workspace 1**, na tarifu **Developer**. V nastavení **Sandboxes** bylo potřeba přidat platební kartu přes **Add card to access Sandboxes**. Do té doby LangSmith vracel `Sandbox feature is not enabled for this organization`. Spotřeba nad zahrnutý limit se podle nastavení účtu účtuje podle využití.

Deklaraci obsahuje [sandbox/__init__.py](sandbox/__init__.py). Agent běží na PC přes `mda dev` a příkazy spouští v Linuxu u LangSmithu. Při testu vytvořil `/workspace/sandbox-check.txt` se třemi řádky. Nástroj `execute` potvrdil počet řádků i prostředí Linux a skončil s kódem 0. Limit příkazu i doba nečinnosti sandboxu jsou nastavené na 600 sekund.

## Fakturoid MCP

Lokální agent `design-studio` při zkoušce přes oficiální MCP server Fakturoidu vypsal vydané faktury. Běžel přes `mda dev` bez nasazení na LangSmith. Po zkoušce byl konektor Fakturoidu odebrán z konfigurace agenta a jeho přístupový token z projektového `.env`. V `tools/mcp.py` zůstává dřívější konfigurace vyhledávání Parallel.

### Jak připojení v budoucnu obnovit

V projektu s `managed-deepagents` byla vyzkoušena verze 0.10.3. Do stávajícího slovníku `servers` předávaného funkci `define_mcp` přidej následující položku a z `managed_deepagents` importuj také `connections`.

```python
"Fakturoid": {
    "transport": "http",
    "url": "https://app.fakturoid.cz/mcp/v1/",
    "connection": connections.get("fakturoid-mcp", {"type": "agent"}),
},
```

Při `mda dev` odpovídá připojení `fakturoid-mcp` proměnná `MDA_DEV_FAKTUROID_MCP`. Obsahuje samotný OAuth access token bez předpony `Bearer`. Osobní údaje pro REST API v3 ani přihlášení jiného MCP klienta tento token neposkytnou. [Lokální připojení v LangSmith](https://docs.langchain.com/langsmith/python/managed-agents-connections#develop-locally)

#### Ruční přihlášení z PowerShellu

Všechny kroky proveď ve stejném okně PowerShellu v kořeni budoucího projektu. Příklad používá veřejného OAuth klienta, jednorázový autorizační kód a PKCE S256. Adresy a podporované parametry zveřejňuje Fakturoid v [metadatech OAuth pro MCP](https://app.fakturoid.cz/.well-known/oauth-authorization-server/mcp/v1).

**1. Jednou zaregistruj klienta.** Výsledek se uloží do `$client`. Hodnotu `$client.client_id` můžeš uchovat pro další přihlášení se stejnou návratovou adresou.

```powershell
$mcp = 'https://app.fakturoid.cz/mcp/v1'
$callback = 'http://127.0.0.1:51839/callback'
$registration = @{
    client_name = 'Design Studio (local)'
    redirect_uris = @($callback)
    grant_types = @('authorization_code')
    response_types = @('code')
    token_endpoint_auth_method = 'none'
    scope = 'mcp'
} | ConvertTo-Json
$client = Invoke-RestMethod -Method Post -Uri "$mcp/oauth/register" `
    -ContentType 'application/json' -Body $registration -ErrorAction Stop
```

**2. Otevři souhlas v prohlížeči.** Při každém přihlášení vytvoř nový verifier a stav.

```powershell
$bytes = [byte[]]::new(48)
$rng = [Security.Cryptography.RandomNumberGenerator]::Create()
$rng.GetBytes($bytes)
$rng.Dispose()
$verifier = [Convert]::ToBase64String($bytes).TrimEnd('=').Replace('+','-').Replace('/','_')
$sha = [Security.Cryptography.SHA256]::Create()
$hash = $sha.ComputeHash([Text.Encoding]::ASCII.GetBytes($verifier))
$sha.Dispose()
$challenge = [Convert]::ToBase64String($hash).TrimEnd('=').Replace('+','-').Replace('/','_')
$state = [guid]::NewGuid().ToString('N')
$params = @{
    client_id = $client.client_id
    redirect_uri = $callback
    response_type = 'code'
    scope = 'mcp'
    resource = $mcp
    state = $state
    code_challenge = $challenge
    code_challenge_method = 'S256'
}
$query = ($params.GetEnumerator() | ForEach-Object {
    $_.Key + '=' + [uri]::EscapeDataString([string]$_.Value)
}) -join '&'
Start-Process "$mcp/oauth?$query"
```

Po potvrzení přístupu zkopíruj celou návratovou adresu z prohlížeče. V tomto ručním postupu na lokálním portu nic neposlouchá, takže `ERR_CONNECTION_REFUSED` je očekávaný. Parametry `code` a `state` jsou už v adresním řádku.

**3. Vyměň kód za token a spusť agenta.** Pro jednorázový test stačí proměnná aktuálního PowerShellu. Tímto postupem se token nevypíše ani neuloží na disk do projektového `.env`.

```powershell
Add-Type -AssemblyName System.Web
$returned = [uri](Read-Host 'Vlož celou návratovou adresu')
$values = [System.Web.HttpUtility]::ParseQueryString($returned.Query)
if ($returned.GetLeftPart([UriPartial]::Path) -cne $callback -or
    $values['state'] -cne $state -or -not $values['code']) {
    throw 'Návratová adresa, stav nebo kód neodpovídají zahájenému přihlášení.'
}
$token = Invoke-RestMethod -Method Post -Uri "$mcp/oauth/token" `
    -ContentType 'application/x-www-form-urlencoded' -ErrorAction Stop -Body @{
        grant_type = 'authorization_code'
        client_id = $client.client_id
        redirect_uri = $callback
        code = $values['code']
        code_verifier = $verifier
        resource = $mcp
    }
if (-not $token.access_token) { throw 'Fakturoid nevrátil access token.' }
$env:MDA_DEV_FAKTUROID_MCP = $token.access_token
mda dev
```

Při původní zkoušce byl token uložen v lokálním souboru `.env` jako `MDA_DEV_FAKTUROID_MCP=<access_token>` a po restartu `mda dev` agent přečetl faktury. Pro zachování tokenu mezi spuštěními použij stejný postup. Soubor s tokenem musí zůstat mimo Git.

### Ověření a ukončení

V chatu agenta zadej například „Přes Fakturoid MCP mi ukaž čísla a částky posledních tří vydaných faktur.“ Použitý rozsah `mcp` umožňuje i jiné operace. Po vypršení tokenu zopakuj autorizaci a výměnu kódu a restartuj agenta.

Pro odpojení zastav agenta, odeber položku serveru a odstraň token z `.env` nebo z aktuální relace PowerShellu (`Remove-Item Env:MDA_DEV_FAKTUROID_MCP`). Souhlas ve Fakturoidu můžeš samostatně odvolat v **Nastavení → Uživatelský účet → Aplikace s přístupem k vašemu účtu**. [Návod Fakturoidu](https://www.fakturoid.cz/podpora/automatizace/mcp-server)
