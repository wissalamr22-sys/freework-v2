<?php
$amount = $argv[1];
$currency = $argv[2];
$success_url = $argv[3];
$failure_url = $argv[4];
$abonnement_id = $argv[5];
$user_id = $argv[6];
$secretKey = $argv[7];

$data = json_encode([
    'amount' => (int) $amount,
    'currency' => $currency,
    'success_url' => $success_url,
    'failure_url' => $failure_url,
    'metadata' => [
        'abonnement_id' => $abonnement_id,
        'user_id' => $user_id,
    ]
]);

$options = [
    'http' => [
        'header'  => "Content-Type: application/json\r\n" .
                     "Authorization: Bearer " . $secretKey . "\r\n",
        'method'  => 'POST',
        'content' => $data,
        'ignore_errors' => true
    ]
];
$context  = stream_context_create($options);
$result = @file_get_contents('https://pay.chargily.net/test/api/v2/checkouts', false, $context);
echo $result;
