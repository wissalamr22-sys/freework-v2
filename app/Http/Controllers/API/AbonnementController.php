<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Abonnement;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Http;
use Illuminate\Support\Facades\Storage;

class AbonnementController extends Controller
{
    // GET /api/abonnements
    public function index(Request $request)
    {
        $abonnement = Abonnement::where('utilisateur_id', $request->user()->id)
            ->where('actif', true)
            ->latest()
            ->first();

        return response()->json([
            'success'    => true,
            'abonnement' => $abonnement,
        ]);
    }

    // POST /api/abonnements/payer
    public function payer(Request $request)
    {
        $request->validate([
            'recu' => 'required|image|mimes:jpeg,png,jpg|max:5120',
        ]);

        $user = $request->user();

        // Step 1: Save the receipt image
        $path     = $request->file('recu')->store('recus', 'public');
        $fullPath = Storage::disk('public')->path($path);
        $mimeType = $request->file('recu')->getMimeType();
        $imageData = base64_encode(file_get_contents($fullPath));

        // Step 2: Send to GPT-4o-mini Vision
        $response = Http::withHeaders([
            'Authorization' => 'Bearer ' . env('OPENAI_API_KEY'),
            'Content-Type'  => 'application/json',
        ])->post('https://api.openai.com/v1/chat/completions', [
            'model' => 'gpt-4o-mini',
            'messages' => [
                [
                    'role' => 'user',
                    'content' => [
                        [
                            'type' => 'text',
                            'text' => "You are reading a CCP Algeria postal bank payment receipt. Extract the total amount paid in Algerian Dinars. Reply with ONE number only, no text, no currency symbol. Example: 300",
                        ],
                        [
                            'type'      => 'image_url',
                            'image_url' => [
                                'url' => "data:{$mimeType};base64,{$imageData}",
                            ],
                        ],
                    ],
                ],
            ],
            'max_tokens' => 20,
        ]);

        // Step 3: Check GPT responded correctly
        if (!$response->successful()) {
            return response()->json([
                'success' => false,
                'message' => "Erreur IA: impossible de lire le recu.",
            ], 500);
        }

        // Step 4: Extract amount from GPT response
        $aiText = trim($response->json('choices.0.message.content'));
        $amount = (int) preg_replace('/[^0-9]/', '', $aiText);

        // Step 5: Match amount to plan
        if ($amount === 300) {
            $type = 'plus';
            $prix = 300;
        } elseif ($amount === 500) {
            $type = 'premium';
            $prix = 500;
        } else {
            return response()->json([
                'success'         => false,
                'message'         => "Montant non reconnu: {$amount} DA. Utilisez 300 DA pour Plus ou 500 DA pour Premium.",
                'montant_detecte' => $amount,
            ], 422);
        }

        // Step 6: Deactivate old subscription
        Abonnement::where('utilisateur_id', $user->id)
            ->where('actif', true)
            ->update(['actif' => false]);

        // Step 7: Create new subscription
        $abonnement = Abonnement::create([
            'utilisateur_id'  => $user->id,
            'user_type'       => $user->role,
            'type'            => $type,
            'date_debut'      => now()->toDateString(),
            'date_fin'        => now()->addMonth()->toDateString(),
            'prix'            => $prix,
            'actif'           => true,
            'recu_image'      => $path,
            'statut_paiement' => 'confirme',
        ]);

        return response()->json([
            'success'         => true,
            'message'         => "Abonnement {$type} active avec succes!",
            'montant_detecte' => $amount,
            'abonnement'      => $abonnement,
        ], 201);
    }
}