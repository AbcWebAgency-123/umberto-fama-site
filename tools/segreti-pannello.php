<?php
/* Scrive su stdout dist/admin/segreti.php per l'accesso al pannello del blog (lo lancia il workflow di deploy).
   Legge dalle variabili d'ambiente (segreti di GitHub):
     BLOG_GITHUB_TOKEN  token fine-grained del repository (Contents: read and write)
     BLOG_UTENTI        una riga per persona: email:password  (le password escono solo come hash bcrypt)
   Uso: php tools/segreti-pannello.php > dist/admin/segreti.php */
declare(strict_types=1);
$token = trim((string) getenv('BLOG_GITHUB_TOKEN'));
$utenti = [];
foreach (preg_split('/\R/', (string) getenv('BLOG_UTENTI')) as $riga) {
    $riga = trim($riga);
    if ($riga === '' || $riga[0] === '#') continue;
    $i = strpos($riga, ':');
    if ($i === false) { fwrite(STDERR, "Riga senza «:» in BLOG_UTENTI, ignorata\n"); continue; }
    $email = strtolower(trim(substr($riga, 0, $i)));
    $password = substr($riga, $i + 1);
    if (!filter_var($email, FILTER_VALIDATE_EMAIL) || strlen($password) < 10) {
        fwrite(STDERR, "Utente ignorato: email non valida o password più corta di 10 caratteri\n"); continue;
    }
    $utenti[$email] = password_hash($password, PASSWORD_BCRYPT, ['cost' => 11]);
}
if ($token === '' || !$utenti) { fwrite(STDERR, "BLOG_GITHUB_TOKEN o BLOG_UTENTI mancanti\n"); exit(1); }
echo "<?php\n// Generato dal workflow di deploy: non modificare, non pubblicare nel repository.\nreturn " .
     var_export(['token' => $token, 'utenti' => $utenti], true) . ";\n";
fwrite(STDERR, count($utenti) . " utenti abilitati al pannello\n");
