<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use Illuminate\Http\Request;

class DashboardController extends Controller
{
    public function stats(Request $request)
    {
        $user = $request->user();
        $stats = [
            'total' => 0,
            'en_cours' => 0,
            'completes' => 0,
        ];

        if ($user->role === 'client') {
            $client = $user->client;
            if ($client) {
                $demandes = $client->demandes;
                if ($demandes) {
                    $stats['total'] = $demandes->count();
                    $stats['en_cours'] = $demandes->where('statut', 'en cours')->count();
                    $stats['completes'] = $demandes->where('statut', 'termine')->count();
                }
            }
        } elseif ($user->role === 'freelancer') {
            $freelancer = $user->freelancer;
            if ($freelancer) {
                $propositions = $freelancer->propositions;
                if ($propositions) {
                    $stats['total'] = $propositions->count();
                    $stats['en_cours'] = $propositions->where('accepted', true)->count(); // Propositions acceptées
                    $stats['completes'] = 0; // Or whatever represents completed
                }
            }
        }

        return response()->json([
            'success' => true,
            'stats' => $stats
        ]);
    }
}
