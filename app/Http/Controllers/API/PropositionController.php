<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Proposition;
use Illuminate\Http\Request;

class PropositionController extends Controller
{
    public function store(Request $request)
    {
        $request->validate([
            'demande_id' => 'required|exists:demandes,id',
        ]);

        $freelancer = $request->user()->freelancer;

        if (!$freelancer) {
            return response()->json(['message' => 'Accès refusé: freelancers uniquement'], 403);
        }

        $alreadyApplied = Proposition::where('freelancer_id', $freelancer->id)
            ->where('demande_id', $request->demande_id)
            ->exists();

        if ($alreadyApplied) {
            return response()->json(['message' => 'Vous avez déjà postulé'], 422);
        }

        $proposition = Proposition::create([
            'freelancer_id'    => $freelancer->id,
            'demande_id'       => $request->demande_id,
            'date_proposition' => now()->toDateString(),
            'accepted'         => false,
        ]);

        return response()->json([
            'success'     => true,
            'proposition' => $proposition->load('freelancer.utilisateur'),
        ], 201);
    }

    public function accept(Request $request, $id)
    {
        $proposition = Proposition::with('demande')->findOrFail($id);

        $proposition->update(['accepted' => true]);
        $proposition->demande->update(['statut' => 'en_cours']);

        return response()->json([
            'success'     => true,
            'proposition' => $proposition,
        ]);
    }

    public function myPropositions(Request $request)
    {
        $freelancer = $request->user()->freelancer;

        $propositions = Proposition::with('demande.client.utilisateur')
            ->where('freelancer_id', $freelancer->id)
            ->latest()
            ->get();

        return response()->json($propositions);
    }
}