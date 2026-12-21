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
header("Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; form-action 'self'; base-uri 'none'");

$segreti = is_file(__DIR__ . '/segreti.php') ? require __DIR__ . '/segreti.php' : null;
session_set_cookie_params(['lifetime' => 0, 'path' => '/admin/', 'secure' => true, 'httponly' => true, 'samesite' => 'Strict']);
session_name('fama_pannello');
session_start();

function pagina(string $corpo, string $script = ''): void {
    echo '<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
       . '<meta name="robots" content="noindex, nofollow"><title>Accesso al blog · Dott. Umberto Fama</title><style>'
       . 'body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f7fff7;color:#173d37;font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}'
       . 'main{width:min(360px,calc(100% - 32px));background:#fff;border:1px solid #c9ddd4;border-radius:14px;padding:28px 24px;box-shadow:0 18px 50px rgba(15,40,36,.12)}'
       . 'h1{font:600 1.3rem/1.3 Georgia,serif;margin:0 0 4px}p{margin:0 0 18px;color:#446e64;font-size:.92rem}'
       . 'label{display:block;font-weight:600;font-size:.9rem;margin:14px 0 6px}input{box-sizing:border-box;width:100%;font:inherit;padding:11px 12px;border:1.5px solid #b7d0c6;border-radius:10px}'
       . 'input:focus{outline:3px solid #a8c5ba;outline-offset:1px;border-color:#173d37}button{margin-top:20px;width:100%;font:inherit;font-weight:600;min-height:46px;border:0;border-radius:999px;background:#173d37;color:#fff;cursor:pointer}'
       . '.err{background:#fbeaea;color:#7a1f1f;border-radius:8px;padding:10px 12px;font-size:.9rem;margin:0 0 6px}</style></head><body><main>'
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
        $errore = 'Troppi tentativi. Riprovi tra 15 minuti.';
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
pagina('<h1>Blog del Dott. Umberto Fama</h1><p>Acceda per scrivere e pubblicare gli articoli.</p>'
    . ($e ? "<p class=\"err\" role=\"alert\">$e</p>" : '')
    . '<form method="post" autocomplete="on"><input type="hidden" name="csrf" value="' . $_SESSION['csrf'] . '">'
    . '<label for="email">Email</label><input id="email" name="email" type="email" required autocomplete="username" autofocus>'
    . '<label for="password">Password</label><input id="password" name="password" type="password" required autocomplete="current-password">'
    . '<button type="submit">Accedi</button></form>');
