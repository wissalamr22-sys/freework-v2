<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Abonnement;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Log;
use Chargily\ChargilyPay\Auth\Credentials;
use Chargily\ChargilyPay\ChargilyPay;

class ChargilyController extends Controller
{
    // POST /api/chargily/checkout
    public function checkout(Request $request)
    {
        $request->validate([
            'type' => 'required|in:plus,premium',
            'success_url' => 'required|url',
            'failure_url' => 'required|url',
        ]);

        $user = $request->user();
        $prix = $request->type === 'premium' ? 500 : 300;

        Abonnement::where('utilisateur_id', $user->id)
            ->where('actif', true)
            ->update(['actif' => false]);

        $abonnement = Abonnement::create([
            'utilisateur_id'  => $user->id,
            'user_type'       => $user->role,
            'type'            => $request->type,
            'date_debut'      => now()->toDateString(),
            'date_fin'        => now()->addMonth()->toDateString(),
            'prix'            => $prix,
            'actif'           => false,
            'statut_paiement' => 'en_attente',
        ]);

        try {
            $secretKey = env('CHARGILY_SECRET_KEY');
            $publicKey = env('CHARGILY_PUBLIC_KEY');

            if (!$secretKey || !$publicKey) {
                throw new \Exception("Les clés API Chargily ne sont pas configurées dans le fichier .env");
            }

            // Initialisation du SDK officiel Chargily
            $credentials = new Credentials([
                'mode' => 'test',
                'public' => $publicKey,
                'secret' => $secretKey,
            ]);
            $chargily = new ChargilyPay($credentials);

            $checkout = $chargily->checkouts()->create([
                "amount" => $prix,
                "currency" => "dzd",
                "success_url" => $request->success_url,
                "failure_url" => $request->failure_url,
                "metadata" => [
                    "abonnement_id" => (string) $abonnement->id,
                    "user_id" => (string) $user->id,
                ]
            ]);

            return response()->json([
                'success' => true,
                'checkout_url' => $checkout->getUrl(),
            ]);
        } catch (\Exception $e) {
            Log::error('Erreur Chargily SDK: ' . $e->getMessage());
            return response()->json([
                'success' => false,
                'message' => 'Erreur lors de la création du paiement via SDK.',
                'error' => $e->getMessage()
            ], 500);
        }
    }

    // POST /api/chargily/webhook
    public function webhook(Request $request)
    {
        $secretKey = env('CHARGILY_SECRET_KEY', 'test_sk_w8x...');
        $publicKey = env('CHARGILY_PUBLIC_KEY', 'test_pk_w8x...');

        $credentials = new Credentials([
            'mode' => 'test',
            'public' => $publicKey,
            'secret' => $secretKey,
        ]);
        $chargily_pay = new ChargilyPay($credentials);

        $webhook = $chargily_pay->webhook()->get();

        if (!$webhook) {
            Log::warning('Chargily Webhook: Invalid signature.');
            return response()->json(['message' => 'Invalid signature'], 403);
        }

        if ($webhook->getType() === 'checkout.paid') {
            $checkout = $webhook->getData();
            $metadata = $checkout->getMetadata() ?? [];
            
            $abonnementId = null;
            if (is_array($metadata)) {
                if (isset($metadata['abonnement_id'])) {
                    $abonnementId = $metadata['abonnement_id'];
                } else {
                    foreach ($metadata as $item) {
                        if (is_array($item) && ($item['key'] ?? '') === 'abonnement_id') {
                            $abonnementId = $item['value'];
                        }
                    }
                }
            } elseif (is_object($metadata) && isset($metadata->abonnement_id)) {
                $abonnementId = $metadata->abonnement_id;
            }

            if ($abonnementId) {
                $abonnement = Abonnement::find($abonnementId);
                if ($abonnement && $abonnement->statut_paiement !== 'confirme') {
                    $abonnement->statut_paiement = 'confirme';
                    $abonnement->actif = true;
                    $abonnement->save();
                    Log::info('Abonnement ' . $abonnementId . ' activé via Chargily.');
                }
            }
        }

        return response()->json(['success' => true]);
    }
}
