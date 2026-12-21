<?php
/* Accesso al pannello del blog (/admin/) con email e password.

   Il pannello (Decap CMS) salva gli articoli nel repository GitHub. Al posto dell'accesso con un account
   GitHub, questa pagina chiede email e password e, se corrette, consegna al pannello il token del
   repository (un token «fine-grained» limitato a questo repository, permesso Contents: read and write).
   Il token resta sul server: lo scrive il workflow di pubblicazione in segreti.php, dai segreti di GitHub
   BLOG_GITHUB_TOKEN e BLOG_UTENTI (una riga per persona: email:password). Le password arrivano qui solo
   come hash bcrypt.

   Protezioni: token CSRF, blocco di 15 minuti dopo 5 tentativi sbagliati per indirizzo IP, consegna del
   token solo alla finestra del pannello sullo stesso dominio, nessuna cache, nessuna indicizzazione. */
declare(strict_types=1);
const ORIGINE = 'https://www.dottorfamaumberto.it';
const MAX_TENTATIVI = 5;
const BLOCCO_SECONDI = 900;

header('Cache-Control: no-store');
header('X-Robots-Tag: noindex, nofollow');
header('X-Frame-Options: DENY');
header('Referrer-Policy: no-referrer');
header("Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; font-src 'self'; img-src 'self'; form-action 'self'; base-uri 'none'");

$segreti = is_file(__DIR__ . '/segreti.php') ? require __DIR__ . '/segreti.php' : null;
session_set_cookie_params(['lifetime' => 0, 'path' => '/admin/', 'secure' => true, 'httponly' => true, 'samesite' => 'Strict']);
session_name('fama_pannello');
session_start();

function pagina(string $corpo, string $script = ''): void {
    echo '<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
       . '<meta name="robots" content="noindex, nofollow"><title>Accesso al blog · Dott. Umberto Fama</title><style>'
       . '@font-face{font-family:Figtree;font-weight:300 900;font-display:swap;src:url(/static/fonts/figtree-latin-wght-normal.woff2) format("woff2")}'
       . '@font-face{font-family:"Playfair Display";font-weight:400 900;font-display:swap;src:url(/static/fonts/playfair-display-latin-wght-normal.woff2) format("woff2")}'
       . '*,*::before,*::after{box-sizing:border-box}'
       . 'body{margin:0;min-height:100vh;display:grid;place-items:center;padding:24px 16px;background:#f7fff7;color:#173d37;font:16px/1.5 Figtree,"Segoe UI",system-ui,sans-serif}'
       . 'main{width:100%;max-width:380px;background:#fff;border:1px solid #c9ddd4;border-radius:16px;padding:30px 26px 26px;box-shadow:0 18px 50px rgba(15,40,36,.10)}'
       . '.logo{display:block;width:52px;height:52px;border-radius:12px;margin:0 0 18px}'
       . 'h1{font:600 1.45rem/1.2 "Playfair Display",Georgia,serif;margin:0 0 6px;letter-spacing:-.01em}p{margin:0 0 18px;color:#446e64;font-size:.94rem}'
       . 'label{display:block;font-weight:600;font-size:.94rem;margin:16px 0 6px}'
       . 'input{width:100%;font:inherit;color:#173d37;padding:12px 14px;border:1.5px solid #c9ddd4;border-radius:10px;background:#fff;min-height:48px}'
       . 'input:focus{outline:none;border-color:#173d37;box-shadow:0 0 0 3px rgba(168,197,186,.6)}'
       . '.pw{position:relative}.pw input{padding-right:92px}'
       . '.mostra{position:absolute;right:6px;top:50%;transform:translateY(-50%);margin:0;width:auto;min-height:36px;padding:0 12px;border-radius:999px;background:#eef6f1;color:#173d37;font-size:.85rem;font-weight:600}'
       . '.mostra:focus-visible,.invia:focus-visible{outline:3px solid #a8c5ba;outline-offset:2px}'
       . 'button{font:inherit;border:0;cursor:pointer}'
       . '.invia{margin-top:22px;width:100%;font-weight:600;min-height:48px;border-radius:999px;background:#173d37;color:#fff}.invia:hover{background:#0f2824}'
       . '.nota{margin:18px 0 0;font-size:.85rem;text-align:center}'
       . '.err{background:#f7e4e7;color:#8c2230;border-radius:10px;padding:10px 12px;font-size:.92rem;margin:0 0 4px}</style></head><body><main>'
       . '<img class="logo" src="/static/img/favicon.svg" alt="" width="52" height="52">'
       . $corpo . '</main>' . ($script ? '<script>' . $script . '</script>' : '') . '</body></html>';
    exit;
}

if (!$segreti || empty($segreti['token']) || empty($segreti['utenti'])) {
    http_response_code(503);
    pagina('<h1>Pannello non ancora attivo</h1><p>Mancano i segreti BLOG_GITHUB_TOKEN e BLOG_UTENTI nel repository GitHub. Dopo averli impostati, ripubblicare il sito.</p>');
}

/* tentativi sbagliati per IP, in un file fuori dalla cartella pubblica se possibile */
$ip = $_SERVER['REMOTE_ADDR'] ?? '0';
$archivio = rtrim(sys_get_temp_dir(), '/') . '/fama-pannello-' . hash('sha256', $ip . __DIR__);
$stato = is_file($archivio) ? (json_decode((string) file_get_contents($archivio), true) ?: []) : [];
$stato = array_values(array_filter($stato, fn($t) => $t > time() - BLOCCO_SECONDI));
$bloccato = count($stato) >= MAX_TENTATIVI;

$errore = '';
if (($_SERVER['REQUEST_METHOD'] ?? 'GET') === 'POST') {
    if ($bloccato) {
        $errore = 'Troppi tentativi. Riprovi tra ' . max(1, (int) ceil((min($stato) + BLOCCO_SECONDI - time()) / 60)) . ' minuti.';
    } elseif (!hash_equals($_SESSION['csrf'] ?? '', (string) ($_POST['csrf'] ?? ''))) {
        $errore = 'Sessione scaduta: riprovi.';
    } else {
        $email = strtolower(trim((string) ($_POST['email'] ?? '')));
        $password = (string) ($_POST['password'] ?? '');
        $hash = $segreti['utenti'][$email] ?? '$2y$10$xvLIH9wqQYQUZ8IAwKRLrugVYa7vEbkc0SrHDUf98NP2xBbqZitNW';  // confronto anche se l'email non esiste
        if (password_verify($password, $hash) && isset($segreti['utenti'][$email])) {
            session_regenerate_id(true);
            @unlink($archivio);
            $dati = json_encode(['token' => $segreti['token'], 'provider' => 'github'], JSON_UNESCAPED_SLASHES);
            $msg = json_encode('authorization:github:success:' . $dati, JSON_UNESCAPED_SLASHES | JSON_HEX_TAG | JSON_HEX_AMP | JSON_HEX_APOS | JSON_HEX_QUOT);
            $origine = json_encode(ORIGINE);
            /* stretta di mano con la finestra del pannello (protocollo OAuth di Decap CMS) */
            pagina('<h1>Accesso eseguito</h1><p>Può chiudere questa finestra se non si chiude da sola.</p>',
                "(function(){var o=window.opener;if(!o){return;}function r(e){if(e.origin!==$origine)return;window.removeEventListener('message',r);"
                . "o.postMessage($msg,e.origin);setTimeout(function(){window.close();},400);}window.addEventListener('message',r);o.postMessage('authorizing:github',$origine);})();");
        }
        $stato[] = time();
        @file_put_contents($archivio, json_encode($stato), LOCK_EX);
        $errore = count($stato) >= MAX_TENTATIVI ? 'Troppi tentativi. Riprovi tra 15 minuti.' : 'Email o password non corrette.';
    }
}

$_SESSION['csrf'] = bin2hex(random_bytes(16));
$e = htmlspecialchars($errore, ENT_QUOTES);
$valore = htmlspecialchars((string) ($_POST['email'] ?? ''), ENT_QUOTES);
pagina('<h1>Blog del Dott. Umberto Fama</h1><p>Acceda per scrivere e pubblicare gli articoli.</p>'
    . ($e ? "<p class=\"err\" role=\"alert\">$e</p>" : '')
    . '<form method="post" autocomplete="on"><input type="hidden" name="csrf" value="' . $_SESSION['csrf'] . '">'
    . '<label for="email">Email</label><input id="email" name="email" type="email" required autocomplete="username" value="' . $valore . '"' . ($valore ? '' : ' autofocus') . '>'
    . '<label for="password">Password</label><div class="pw"><input id="password" name="password" type="password" required autocomplete="current-password"' . ($valore ? ' autofocus' : '') . '>'
    . '<button type="button" class="mostra" aria-controls="password" aria-pressed="false">Mostra</button></div>'
    . '<button type="submit" class="invia">Accedi</button></form>'
    . '<p class="nota">Password dimenticata? La chieda all\'amministratore del sito.</p>',
    "document.querySelector('.mostra').addEventListener('click',function(){var i=document.getElementById('password'),v=i.type==='password';i.type=v?'text':'password';this.textContent=v?'Nascondi':'Mostra';this.setAttribute('aria-pressed',v);i.focus();});");
