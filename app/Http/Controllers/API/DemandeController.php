<?php

namespace App\Http\Controllers\API;

use App\Http\Controllers\Controller;
use App\Models\Demande;
use Illuminate\Http\Request;

class DemandeController extends Controller
{
    public function index()
    {
        $demandes = Demande::with('client.utilisateur')
            ->where('statut', 'ouverte')
            ->latest()
            ->paginate(15);

        return response()->json($demandes);
    }

    public function store(Request $request)
    {
        $request->validate([
            'description'     => 'required|string|min:20',
            'budget'          => 'nullable|numeric|min:0',
            'deadline'        => 'nullable|date|after:today',
            'date_expiration' => 'nullable|date|after:today',
        ]);

        $client = $request->user()->client;

        if (!$client) {
            return response()->json(['message' => 'Accès refusé: clients uniquement'], 403);
        }

        $demande = Demande::create([
            'client_id'        => $client->id,
            'description'      => $request->description,
            'date_publication' => now()->toDateString(),
            'budget'           => $request->budget,
            'deadline'         => $request->deadline,
            'date_expiration'  => $request->date_expiration,
            'statut'           => 'ouverte',
        ]);

        return response()->json([
            'success' => true,
            'demande' => $demande->load('client.utilisateur'),
        ], 201);
    }

    public function show($id)
    {
        $demande = Demande::with([
            'client.utilisateur',
            'propositions.freelancer.utilisateur',
        ])->findOrFail($id);

        return response()->json($demande);
    }

    public function update(Request $request, $id)
    {
        $demande = Demande::findOrFail($id);

        $demande->update($request->only([
            'description', 'budget', 'deadline', 'statut',
        ]));

        return response()->json(['success' => true, 'demande' => $demande]);
    }

    public function destroy($id)
    {
        Demande::findOrFail($id)->delete();

        return response()->json(['message' => 'Demande supprimée']);
    }
}