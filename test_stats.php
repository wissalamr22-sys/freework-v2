<?php
require __DIR__.'/vendor/autoload.php';
$app = require_once __DIR__.'/bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();

$user = App\Models\Utilisateur::find(4);
$stats = [
    'total' => 0,
    'en_cours' => 0,
    'completes' => 0,
];
$freelancer = $user->freelancer;
if ($freelancer) {
    $propositions = $freelancer->propositions;
    if ($propositions) {
        $stats['total'] = $propositions->count();
        $stats['en_cours'] = $propositions->where('accepted', true)->count();
        $stats['completes'] = 0;
    }
}
echo json_encode($stats);
