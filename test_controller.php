<?php
require 'vendor/autoload.php';
$app = require_once 'bootstrap/app.php';
$app->make('Illuminate\Contracts\Console\Kernel')->bootstrap();

$request = Illuminate\Http\Request::create('/api/chargily/checkout', 'POST', [
    'type' => 'plus', 
    'success_url' => 'http://localhost:3000/success', 
    'failure_url' => 'http://localhost:3000/fail'
]);

$user = App\Models\Utilisateur::first();
if (!$user) { echo "No user found\n"; exit; }
$request->setUserResolver(function() use ($user) { return $user; });

// Use the controller directly
$controller = new App\Http\Controllers\API\ChargilyController();
try {
    $response = $controller->checkout($request);
    echo "STATUS: " . $response->getStatusCode() . "\n";
    echo "CONTENT:\n" . $response->getContent() . "\n";
} catch (\Throwable $e) {
    echo "EXCEPTION: " . $e->getMessage() . "\n";
    echo $e->getTraceAsString();
}
